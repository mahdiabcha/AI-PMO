from __future__ import annotations
import re
from app.models.domain import Requirements, RequirementItem

REQ_PATTERNS = [
    r"\bmust\b",
    r"\bshall\b",
    r"\brequired\b",
    r"\bdoit\b",
    r"\bobligatoire\b",
]

NFR_KEYWORDS = ["security", "sécurité", "performance", "scalable", "sla", "audit", "logging", "rbac", "mfa"]

def requirement_node(state: dict) -> dict:
    req: Requirements = state["requirements"]
    items = []
    idx = 1

    for s in req.sections:
        for sent in re.split(r"[.\n]", s.body):
            t = sent.strip()
            if not t:
                continue
            low = t.lower()
            if any(re.search(p, low) for p in REQ_PATTERNS):
                kind = "FUNCTIONAL"
                if any(k in low for k in NFR_KEYWORDS):
                    kind = "NON_FUNCTIONAL"
                items.append(RequirementItem(id=f"REQ-{idx:03d}", kind=kind, text=t, source_section=s.title))
                idx += 1

    # open questions if too few requirements
    open_q = []
    if len(items) < 3:
        open_q.append("Le cahier des charges est-il complet (acteurs, scope, contraintes) ?")
        open_q.append("Y a-t-il une deadline ou un budget à respecter ?")

    req.items = items
    req.open_questions = open_q
    return {"requirements": req}
