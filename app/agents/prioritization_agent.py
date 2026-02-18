from __future__ import annotations
from app.models.domain import Backlog, PrioritizedBacklog, PrioritizedStory
from app.services.scoring import wsjf_for_story

def prioritization_node(state: dict) -> dict:
    bl: Backlog = state["backlog"]
    scored = []
    for st in bl.stories:
        w = wsjf_for_story(st)
        scored.append((w.score, st, w))

    scored.sort(key=lambda x: x[0], reverse=True)

    out = []
    for rank, (_, st, w) in enumerate(scored, start=1):
        out.append(
            PrioritizedStory(
                **st.model_dump(),
                wsjf=w,
                rank=rank,
                rationale="Priorisé via WSJF (valeur/urgence/risque vs taille).",
            )
        )
    return {"prioritized_backlog": PrioritizedBacklog(stories=out)}
