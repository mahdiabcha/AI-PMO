from __future__ import annotations
from app.models.domain import PrioritizedBacklog, Resources
from app.services.scheduler import allocate_greedy
from app.core.config import settings

def allocation_node(state: dict) -> dict:
    pb: PrioritizedBacklog = state["prioritized_backlog"]
    res: Resources = state["resources"]
    alloc = allocate_greedy(
        backlog=pb,
        resources=res,
        start_date=settings.start_date,
        sprint_len_days=settings.sprint_length_days,
    )
    return {"allocations": alloc}
