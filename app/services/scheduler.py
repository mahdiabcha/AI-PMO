from __future__ import annotations
from datetime import date, timedelta
from app.models.domain import Allocations, SprintPlan, Assignment, PrioritizedBacklog, Resources

def build_sprints(start_date: str, sprint_len_days: int, num_sprints: int) -> list[SprintPlan]:
    y, m, d = [int(x) for x in start_date.split("-")]
    cur = date(y, m, d)
    plans = []
    for i in range(1, num_sprints + 1):
        s = cur
        e = cur + timedelta(days=sprint_len_days - 1)
        plans.append(SprintPlan(sprint_id=f"S{i}", start_date=str(s), end_date=str(e), assignments=[]))
        cur = e + timedelta(days=1)
    return plans

def allocate_greedy(backlog: PrioritizedBacklog, resources: Resources, start_date: str, sprint_len_days: int) -> Allocations:
    people = resources.people
    if not people:
        return Allocations(plans=[])

    total_sp = sum(s.estimate_sp for s in backlog.stories)
    avg_cap = max(1, sum(p.capacity_sp_per_sprint for p in people))
    num_sprints = max(1, (total_sp + avg_cap - 1) // avg_cap)

    sprints = build_sprints(start_date, sprint_len_days, int(num_sprints))

    caps = {p.name: p.capacity_sp_per_sprint for p in people}
    sprint_idx = 0

    for st in backlog.stories:
        placed = False
        attempts = 0
        while not placed and attempts < len(sprints) * len(people):
            sp = st.estimate_sp
            for p in people:
                if caps[p.name] >= sp:
                    sprints[sprint_idx].assignments.append(Assignment(story_id=st.id, assignee=p.name, sp=sp))
                    caps[p.name] -= sp
                    placed = True
                    break
            if not placed:
                sprint_idx = min(sprint_idx + 1, len(sprints) - 1)
                # reset caps per sprint boundary (simplified)
                if sprint_idx < len(sprints):
                    caps = {p.name: p.capacity_sp_per_sprint for p in people}
            attempts += 1

        if not placed:
            # could not place: leave unassigned in last sprint as "overflow"
            sprints[-1].assignments.append(Assignment(story_id=st.id, assignee="UNASSIGNED", sp=st.estimate_sp))

    return Allocations(plans=sprints)
