from __future__ import annotations
from app.models.domain import Dependencies, PrioritizedBacklog
from app.services.cpm import compute_cpm
from app.core.config import settings

def critical_path_node(state: dict) -> dict:
    deps: Dependencies = state["dependencies"]
    pb: PrioritizedBacklog = state["prioritized_backlog"]

    # Convert SP -> days (approx): velocity per sprint / sprint days
    sp_per_day = settings.team_velocity_sp_per_sprint / max(settings.sprint_length_days, 1)
    sp_to_days = 1.0 / max(sp_per_day, 0.1)

    cp = compute_cpm(deps, pb, sp_to_days)
    return {"critical_path": cp}
