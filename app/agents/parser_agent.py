from __future__ import annotations
from app.models.domain import Requirements, Section

def parse_sections(raw_text: str) -> list[Section]:
    lines = raw_text.splitlines()
    sections: list[Section] = []
    cur_title = "General"
    cur_body: list[str] = []

    def flush():
        nonlocal cur_title, cur_body
        body = "\n".join(cur_body).strip()
        if body:
            sections.append(Section(title=cur_title, body=body))
        cur_body = []

    for ln in lines:
        if ln.strip().startswith("#"):
            flush()
            cur_title = ln.strip().lstrip("#").strip() or "Untitled"
        else:
            cur_body.append(ln)
    flush()
    return sections

def parser_node(state: dict) -> dict:
    raw = state["raw_text"]
    sections = parse_sections(raw)
    req = Requirements(sections=sections)
    return {"requirements": req}
