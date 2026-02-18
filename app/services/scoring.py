from __future__ import annotations
from app.models.domain import Story, WSJF

HIGH_VALUE = ["payment", "billing", "security", "compliance", "auth", "login", "incident", "breach"]
HIGH_RISK_REDUCTION = ["encryption", "audit", "logging", "rbac", "mfa", "backup", "rate limit"]

def _keyword_score(text: str, keywords: list[str]) -> int:
    t = text.lower()
    hits = sum(1 for k in keywords if k in t)
    if hits >= 3:
        return 10
    if hits == 2:
        return 8
    if hits == 1:
        return 6
    return 3

def wsjf_for_story(story: Story) -> WSJF:
    base_text = f"{story.title} {story.i_want} {story.so_that} " + " ".join(story.tags)
    bv = _keyword_score(base_text, HIGH_VALUE)
    rr = _keyword_score(base_text, HIGH_RISK_REDUCTION)
    tc = 5  # configurable (deadline etc.) — kept simple here
    js = story.estimate_sp
    score = round((bv + tc + rr) / max(js, 1), 3)
    return WSJF(
        business_value=bv,
        time_criticality=tc,
        risk_reduction=rr,
        job_size=js,
        score=score,
    )
