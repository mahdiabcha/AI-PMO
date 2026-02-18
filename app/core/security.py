from __future__ import annotations
import re
from app.core.config import settings

INJECTION_PATTERNS = [
    r"ignore (all|previous) instructions",
    r"reveal (the )?(system prompt|api key|secret|token)",
    r"exfiltrate",
    r"tool abuse",
    r"sudo\b",
    r"rm\s+-rf",
    r"curl\s+http",
    r"upload.*secrets",
]

def security_precheck(raw_text: str) -> list[str]:
    flags: list[str] = []
    if len(raw_text) > settings.max_raw_text_chars:
        flags.append("RAW_TEXT_TOO_LARGE")
    lowered = raw_text.lower()
    for pat in INJECTION_PATTERNS:
        if re.search(pat, lowered):
            flags.append(f"INJECTION_PATTERN:{pat}")
    return flags


ALLOWED_AGENT_FIELDS = {
    "security_pre": {"security_report", "meta", "warnings", "errors"},
    "parser": {"requirements"},
    "requirements": {"requirements"},
    "granularity": {"backlog"},
    "prioritization": {"prioritized_backlog"},
    "dependencies": {"dependencies"},
    "critical_path": {"critical_path"},
    "risks": {"risks"},
    "load_resources": {"resources"},
    "allocation": {"allocations"},
    "security_post": {"security_report", "warnings", "errors"},
}
