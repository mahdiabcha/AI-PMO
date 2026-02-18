from __future__ import annotations
import networkx as nx
from app.models.domain import PrioritizedBacklog, Dependencies, DependencyEdge

def dependency_node(state: dict) -> dict:
    pb: PrioritizedBacklog = state["prioritized_backlog"]
    edges = []

    # Heuristique simple: chaque story dépend de la précédente (chaîne)
    for i in range(1, len(pb.stories)):
        edges.append(DependencyEdge(from_id=pb.stories[i-1].id, to_id=pb.stories[i].id, type="BLOCKS"))

    deps = Dependencies(edges=edges, cycles=[])
    # detect cycles
    G = nx.DiGraph()
    for e in edges:
        G.add_edge(e.from_id, e.to_id)
    try:
        cyc = list(nx.simple_cycles(G))
        deps.cycles = cyc
    except Exception:
        deps.cycles = []
    return {"dependencies": deps}
