import re
from pathlib import Path
import configs as cfg


HEADING_RE = re.compile(r"#{1,3} ")

def _sections(text):
    """Split on h1-h3 headings, ignoring '#' comments inside code fences."""

    sections,current,in_fence = [], [], False
    for line in text.splitlines():
        if line.strip().startwith("```"):
            in_fence = not in_fence

        if not in_fence and HEADING_RE.match(line) and current:
            sections.append("\n".join(current))
            current =[]
        current.append(line)


    if current:
        sections.append("\n".join(current))
    return sections

def _split_long(section):

    buf = ""
    for para in section.split("\n\n"):
        if buf and len(buf) + len(para) > cfg.MAX_CHARS:
            yield buf.strip()
            buf = ""
        buf +=para + "\n\n"

    if buf.strip():
        yield buf.strip()

def chunk_file(path:Path,root:Path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"\{\*.*?\*\}", "", text)  
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    source = str(path.relative_to(root))

    for section in _sections(text):
        section = section.strip()
        if len(section) < cfg.MIN_CHARS:
            continue

        first = section.splitlines()[0]
        heading = first.lstrip("# ").strip() if first.startswith("#") else path.stem

        for piece in _split_long(section):
            if len(piece) >= cfg.MIN_CHARS:
                yield {"source": source, "heading": heading, "content": piece}