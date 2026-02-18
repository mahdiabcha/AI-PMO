from __future__ import annotations
from app.models.domain import ProjectState, SecurityReport, Meta
from app.core.security import security_precheck

def security_pre_node(state: dict) -> dict:
    raw = state.get("raw_text", "")
    flags = security_precheck(raw)
    report = SecurityReport(pre_flags=flags, post_flags=[], passed=(len(flags) == 0))
    meta: Meta = state["meta"]
    if flags:
        meta.status = "REQUIRES_REVIEW"
        state_warnings = list(state.get("warnings", []))
        state_warnings.append("Security precheck flagged input; human review recommended.")
        return {"security_report": report, "meta": meta, "warnings": state_warnings}
    return {"security_report": report, "meta": meta}

def security_post_node(state: dict) -> dict:
    report: SecurityReport = state.get("security_report", SecurityReport())
    post_flags = []
    # basic consistency checks
    if not state.get("prioritized_backlog"):
        post_flags.append("MISSING_PRIORITIZED_BACKLOG")
    if not state.get("allocations"):
        post_flags.append("MISSING_ALLOCATIONS")
    report.post_flags = post_flags
    report.passed = report.passed and (len(post_flags) == 0)
    if post_flags:
        meta = state["meta"]
        meta.status = "REQUIRES_REVIEW"
        warnings = list(state.get("warnings", []))
        warnings.append("Security postcheck flagged missing outputs; human review recommended.")
        return {"security_report": report, "meta": meta, "warnings": warnings}
    return {"security_report": report}
