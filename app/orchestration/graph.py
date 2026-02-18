from __future__ import annotations

import hashlib
import uuid
from typing import TypedDict

from langgraph.graph import START, END, StateGraph

from app.models.domain import (
    Meta,
    SecurityReport,
    Requirements,
    Backlog,
    PrioritizedBacklog,
    Dependencies,
    CriticalPath,
    RiskRegister,
    Resources,
    Allocations,
    ProjectState,
)
from app.core.security import ALLOWED_AGENT_FIELDS
from app.agents.security_agent import security_pre_node, security_post_node
from app.agents.parser_agent import parser_node
from app.agents.requirement_agent import requirement_node
from app.agents.granularity_agent import granularity_node
from app.agents.prioritization_agent import prioritization_node
from app.agents.dependency_agent import dependency_node
from app.agents.critical_path_agent import critical_path_node
from app.agents.risk_agent import risk_node
from app.agents.allocation_agent import allocation_node
from app.services.resource_db import load_resources
from app.core.config import settings


class ProjectStateDict(TypedDict, total=False):
    raw_text: str
    meta: Meta
    security_report: SecurityReport
    requirements: Requirements
    backlog: Backlog
    prioritized_backlog: PrioritizedBacklog
    dependencies: Dependencies
    critical_path: CriticalPath
    risks: RiskRegister
    resources: Resources
    allocations: Allocations
    warnings: list[str]
    errors: list[str]


def _spec_hash(raw_text: str) -> str:
    return hashlib.sha256(raw_text.encode("utf-8")).hexdigest()[:16]


def init_state(raw_text: str) -> ProjectStateDict:
    run_id = str(uuid.uuid4())
    trace_id = str(uuid.uuid4())

    meta = Meta(
        run_id=run_id,
        trace_id=trace_id,
        spec_version=_spec_hash(raw_text),
        status="DRAFT",
        iteration=0,
    )

    # IMPORTANT: on garde des objets Pydantic dans le state (pas dict),
    # pour que les agents puissent faire meta.status, etc.
    return ProjectStateDict(
        raw_text=raw_text,
        meta=meta,
        security_report=SecurityReport(),
        requirements=Requirements(),
        backlog=Backlog(),
        prioritized_backlog=PrioritizedBacklog(),
        dependencies=Dependencies(),
        critical_path=CriticalPath(),
        risks=RiskRegister(),
        resources=Resources(),
        allocations=Allocations(),
        warnings=[],
        errors=[],
    )


def guard_update(node_name: str, update: dict) -> dict:
    allowed = ALLOWED_AGENT_FIELDS.get(node_name)
    if allowed is None:
        raise ValueError(f"Unknown node for guard: {node_name}")
    extra = set(update.keys()) - set(allowed)
    if extra:
        raise ValueError(f"Node '{node_name}' attempted to update forbidden fields: {sorted(extra)}")
    return update


def load_resources_node(state: dict) -> dict:
    res = load_resources(settings.db_path)
    return {"resources": res}


def route_after_security_pre(state: dict) -> str:
    meta: Meta = state["meta"]
    if meta.status == "REQUIRES_REVIEW":
        return "security_post"
    return "parser"


def route_after_dependencies(state: dict) -> str:
    deps: Dependencies = state["dependencies"]
    meta: Meta = state["meta"]
    if deps.cycles and meta.iteration < 1:
        meta.iteration += 1
        return "granularity"
    return "critical_path"


def build_graph():
    g = StateGraph(ProjectStateDict)

    g.add_node("security_pre", lambda s: guard_update("security_pre", security_pre_node(s)))
    g.add_node("parser", lambda s: guard_update("parser", parser_node(s)))
    g.add_node("requirements", lambda s: guard_update("requirements", requirement_node(s)))
    g.add_node("granularity", lambda s: guard_update("granularity", granularity_node(s)))
    g.add_node("prioritization", lambda s: guard_update("prioritization", prioritization_node(s)))
    g.add_node("dependencies", lambda s: guard_update("dependencies", dependency_node(s)))
    g.add_node("critical_path", lambda s: guard_update("critical_path", critical_path_node(s)))
    g.add_node("risks", lambda s: guard_update("risks", risk_node(s)))
    g.add_node("load_resources", lambda s: guard_update("load_resources", load_resources_node(s)))
    g.add_node("allocation", lambda s: guard_update("allocation", allocation_node(s)))
    g.add_node("security_post", lambda s: guard_update("security_post", security_post_node(s)))

    g.add_edge(START, "security_pre")
    g.add_conditional_edges("security_pre", route_after_security_pre, {
        "parser": "parser",
        "security_post": "security_post",
    })

    g.add_edge("parser", "requirements")
    g.add_edge("requirements", "granularity")
    g.add_edge("granularity", "prioritization")
    g.add_edge("prioritization", "dependencies")

    g.add_conditional_edges("dependencies", route_after_dependencies, {
        "granularity": "granularity",
        "critical_path": "critical_path",
    })

    g.add_edge("critical_path", "risks")
    g.add_edge("risks", "load_resources")
    g.add_edge("load_resources", "allocation")
    g.add_edge("allocation", "security_post")
    g.add_edge("security_post", END)

    return g.compile()
