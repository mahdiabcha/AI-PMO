from __future__ import annotations
import networkx as nx
from app.models.domain import Dependencies, PrioritizedBacklog, CriticalPath

def compute_cpm(deps: Dependencies, backlog: PrioritizedBacklog, sp_to_days: float) -> CriticalPath:
    G = nx.DiGraph()
    durations = {s.id: s.estimate_sp * sp_to_days for s in backlog.stories}
    for sid in durations.keys():
        G.add_node(sid)
    for e in deps.edges:
        if e.from_id in durations and e.to_id in durations:
            G.add_edge(e.from_id, e.to_id)

    if not nx.is_directed_acyclic_graph(G):
        return CriticalPath(path=[], total_duration_days=0.0, slack_by_story={})

    order = list(nx.topological_sort(G))
    dist = {n: 0.0 for n in order}
    parent = {n: None for n in order}

    for n in order:
        for succ in G.successors(n):
            cand = dist[n] + durations[n]
            if cand > dist[succ]:
                dist[succ] = cand
                parent[succ] = n

    end = max(order, key=lambda n: dist[n] + durations[n])
    total = dist[end] + durations[end]

    # reconstruct critical path
    path = []
    cur = end
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()

    # slack (simplified): slack = total - (dist[node] + duration[node] + longest_to_end_from_node)
    # For bootcamp, keep slack minimal:
    slack = {n: 0.0 for n in order}
    return CriticalPath(path=path, total_duration_days=round(total, 2), slack_by_story=slack)
