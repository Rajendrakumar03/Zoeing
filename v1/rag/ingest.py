import time
import hashlib

from django.db import transaction

from v1.models.rag_models import DocChunk
from v1.models.material_models import Materials
# from v1.rag.catalog import read_materials
from v1.rag.llm import embed_documents

BATCH = 50

def _clean(value) -> str:
    return " ".join(str(value).split()) if value else ""


def material_to_record(m) -> dict | None:
    """Turn a Materials row into the text we embed (same format as before)."""
    title = _clean(m.product_code) or _clean(m.name)
    if not title:
        return None
    category = _clean(m.category.name) if m.category_id else ""
    sub = _clean(m.sub_category.name) if m.sub_category_id else ""
    source = f"{category} > {sub}"
    content = (
        f"Product: {title}\n"
        f"Type: {_clean(m.name)}\n"
        f"Brand: {_clean(m.brand.name) if m.brand_id else ''}\n"
        f"Category: {source}\n"
        f"Description: {_clean(m.description)}"
    )
    return {
        "source": source,
        "heading": title,
        "content": content,
        "content_hash": hashlib.sha256(content.encode("utf-8")).hexdigest(),
    }


def sync_materials_index(log=print, pause=1.0) -> dict:
    """Make the vector index match the Materials table.

    Only new or changed materials are embedded, so it is cheap to call often
    and safe to re-run after a failure.
    """
    existing = dict(
        DocChunk.objects.filter(material__isnull=False)
        .values_list("material_id", "content_hash")
    )

    todo, total = [], 0
    qs = Materials.objects.select_related("category", "sub_category", "brand")
    for m in qs.iterator():
        rec = material_to_record(m)
        if rec is None:
            continue
        total += 1
        if existing.get(m.pk) != rec["content_hash"]:
            todo.append((m.pk, rec))

    if not todo:
        return {"embedded": 0, "unchanged": total}

    # Embed everything first, so a Gemini failure leaves the current index untouched.
    vectors = []
    for i in range(0, len(todo), BATCH):
        vectors += embed_documents([rec["content"] for _, rec in todo[i : i + BATCH]])
        log(f"  embedded {min(i + BATCH, len(todo))}/{len(todo)}")
        if i + BATCH < len(todo):
            time.sleep(pause)  # stay under free-tier requests-per-minute limits

    with transaction.atomic():
        for (pk, rec), vec in zip(todo, vectors):
            DocChunk.objects.update_or_create(
                material_id=pk, defaults={**rec, "embedding": vec}
            )

    return {"embedded": len(todo), "unchanged": total - len(todo)}