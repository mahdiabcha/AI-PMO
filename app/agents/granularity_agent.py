from __future__ import annotations
from app.models.domain import Requirements, Backlog, Story

def granularity_node(state: dict) -> dict:
    req: Requirements = state["requirements"]
    stories = []
    sp = 3
    for i, r in enumerate(req.items, start=1):
        title = r.text[:60] + ("..." if len(r.text) > 60 else "")
        stories.append(
            Story(
                id=f"US-{i:03d}",
                title=title,
                as_a="utilisateur",
                i_want=r.text,
                so_that="réaliser l’objectif métier",
                acceptance_criteria=[
                    f"Given un contexte valide, When l’action est réalisée, Then le résultat respecte: {r.text}"
                ],
                estimate_sp=sp,
                tags=[r.kind.lower()],
                traceability=[f"{r.source_section}:{r.id}" if r.source_section else r.id],
            )
        )
        # small variation
        sp = 2 if sp == 3 else 3

    return {"backlog": Backlog(stories=stories)}
