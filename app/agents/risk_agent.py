from __future__ import annotations
from app.models.domain import Requirements, RiskRegister, Risk

def risk_node(state: dict) -> dict:
    req: Requirements = state["requirements"]
    risks = []
    rid = 1

    for q in req.open_questions:
        risks.append(
            Risk(
                id=f"R-{rid:03d}",
                description=q,
                category="SCOPE",
                probability=3,
                impact=3,
                score=9,
                mitigation="Clarifier avec PO/PM et documenter les décisions (ADR).",
                owner="PMO",
                linked_story_ids=[],
            )
        )
        rid += 1

    # NFR implies security risk
    for it in req.items:
        if it.kind == "NON_FUNCTIONAL" and "security" in it.text.lower():
            risks.append(
                Risk(
                    id=f"R-{rid:03d}",
                    description="Risque de non-conformité sécurité si NFR mal implémentées.",
                    category="SECURITY",
                    probability=3,
                    impact=4,
                    score=12,
                    mitigation="Security review + tests (SAST/DAST) + threat modeling.",
                    owner="Security",
                    linked_story_ids=[],
                )
            )
            rid += 1

    return {"risks": RiskRegister(risks=risks)}
    