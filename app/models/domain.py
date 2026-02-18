from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal, Optional


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Meta(StrictModel):
    run_id: str
    trace_id: str
    spec_version: str
    status: Literal["DRAFT", "REQUIRES_REVIEW", "FAILED", "DONE"] = "DRAFT"
    iteration: int = 0


class SecurityReport(StrictModel):
    pre_flags: list[str] = []
    post_flags: list[str] = []
    passed: bool = True


class Section(StrictModel):
    title: str
    body: str


class RequirementItem(StrictModel):
    id: str
    kind: Literal["FUNCTIONAL", "NON_FUNCTIONAL", "CONSTRAINT"]
    text: str
    source_section: Optional[str] = None


class Requirements(StrictModel):
    sections: list[Section] = []
    items: list[RequirementItem] = []
    assumptions: list[str] = []
    open_questions: list[str] = []


class Story(StrictModel):
    id: str
    title: str
    as_a: str
    i_want: str
    so_that: str
    acceptance_criteria: list[str]
    estimate_sp: int = Field(ge=1, le=13)
    tags: list[str] = []
    traceability: list[str] = []


class Backlog(StrictModel):
    stories: list[Story] = []


class WSJF(StrictModel):
    business_value: int = Field(ge=1, le=10)
    time_criticality: int = Field(ge=1, le=10)
    risk_reduction: int = Field(ge=1, le=10)
    job_size: int = Field(ge=1, le=13)
    score: float


class PrioritizedStory(Story):
    wsjf: WSJF
    rank: int
    rationale: str


class PrioritizedBacklog(StrictModel):
    stories: list[PrioritizedStory] = []


class DependencyEdge(StrictModel):
    from_id: str
    to_id: str
    type: Literal["BLOCKS", "REQUIRES_DATA", "REQUIRES_API", "REQUIRES_APPROVAL"] = "BLOCKS"


class Dependencies(StrictModel):
    edges: list[DependencyEdge] = []
    cycles: list[list[str]] = []


class CriticalPath(StrictModel):
    path: list[str] = []
    total_duration_days: float = 0.0
    slack_by_story: dict[str, float] = {}


class Risk(StrictModel):
    id: str
    description: str
    category: Literal["TECH", "SECURITY", "SCOPE", "DEPENDENCY", "DELIVERY"] = "TECH"
    probability: int = Field(ge=1, le=5)
    impact: int = Field(ge=1, le=5)
    score: int
    mitigation: str
    owner: str
    linked_story_ids: list[str] = []


class RiskRegister(StrictModel):
    risks: list[Risk] = []


class Resource(StrictModel):
    name: str
    stack: list[str]
    level: Literal["JUNIOR", "SENIOR"]
    availability: Literal["FULL_TIME", "PART_TIME"]
    capacity_sp_per_sprint: int = Field(ge=1, le=80)


class Resources(StrictModel):
    people: list[Resource] = []


class Assignment(StrictModel):
    story_id: str
    assignee: str
    sp: int


class SprintPlan(StrictModel):
    sprint_id: str
    start_date: str
    end_date: str
    assignments: list[Assignment] = []


class Allocations(StrictModel):
    plans: list[SprintPlan] = []


class ProjectState(StrictModel):
    raw_text: str
    meta: Meta
    security_report: SecurityReport = SecurityReport()
    requirements: Requirements = Requirements()
    backlog: Backlog = Backlog()
    prioritized_backlog: PrioritizedBacklog = PrioritizedBacklog()
    dependencies: Dependencies = Dependencies()
    critical_path: CriticalPath = CriticalPath()
    risks: RiskRegister = RiskRegister()
    resources: Resources = Resources()
    allocations: Allocations = Allocations()
    warnings: list[str] = []
    errors: list[str] = []
