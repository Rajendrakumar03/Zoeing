"""Read the Materials master-data Excel file into RAG-ready records."""
from openpyxl import load_workbook

REQUIRED = ["category", "sub_category", "material_name", "product_code", "description", "brand"]


def _clean(value) -> str:
    """Collapse newlines / repeated spaces; None -> ''."""
    return " ".join(str(value).split()) if value is not None else ""


def read_materials(path):
    """Yield {"source", "heading", "content"} dicts, one per material row.

    Columns are found by header name, so the empty `count` / `price` columns and
    the unnamed serial-number column are ignored.
    """
    wb = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = wb.active.iter_rows(values_only=True)
        header = [str(h).strip().lower() if h is not None else "" for h in next(rows)]
        idx = {name: i for i, name in enumerate(header) if name}
        missing = [c for c in REQUIRED if c not in idx]
        if missing:
            raise ValueError(f"Missing columns in Excel header: {missing}")

        for r in rows:
            def get(name):
                i = idx[name]
                return _clean(r[i]) if i < len(r) else ""

            title, desc = get("product_code"), get("description")
            if not title or not desc:
                continue  # skip blank / unfinished rows

            category, sub = get("category"), get("sub_category")
            content = (
                f"Product: {title}\n"
                f"Type: {get('material_name')}\n"
                f"Brand: {get('brand')}\n"
                f"Category: {category} > {sub}\n"
                f"Description: {desc}"
            )
            yield {"source": f"{category} > {sub}", "heading": title, "content": content}
    finally:
        wb.close()