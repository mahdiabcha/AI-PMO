from __future__ import annotations
import json
from pathlib import Path
from app.models.domain import (
    Requirements, Backlog, PrioritizedBacklog, Dependencies, CriticalPath,
    RiskRegister, Resources, Allocations, ProjectState
)

OUT = Path("contracts")
OUT.mkdir(parents=True, exist_ok=True)

MODELS = {
    "requirements.schema.json": Requirements,
    "backlog.schema.json": Backlog,
    "prioritized_backlog.schema.json": PrioritizedBacklog,
    "dependencies.schema.json": Dependencies,
    "critical_path.schema.json": CriticalPath,
    "risks.schema.json": RiskRegister,
    "resources.schema.json": Resources,
    "allocations.schema.json": Allocations,
    "project_state.schema.json": ProjectState,
}

def main():
    for filename, model in MODELS.items():
        schema = model.model_json_schema()
        (OUT / filename).write_text(json.dumps(schema, indent=2), encoding="utf-8")
    print("Contracts exported to ./contracts")

if __name__ == "__main__":
    main()
