from __future__ import annotations

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from app.core.config import settings
from app.core.logging import configure_logging, logger
from app.orchestration.graph import build_graph, init_state
from app.models.domain import ProjectState

configure_logging()
app = FastAPI(title="AI Project Intelligence & Resource-Aware PMO", version="0.1.0")

graph = build_graph()

class DraftRequest(BaseModel):
    raw_text: str = Field(min_length=20)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/v1/projects/draft", response_model=ProjectState)
def draft(req: DraftRequest, x_api_key: str | None = Header(default=None)):
    if settings.api_key and x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")

    state = init_state(req.raw_text)  # dict state with Pydantic objects inside
    logger.info(
        "draft_started",
        run_id=state["meta"].run_id,
        trace_id=state["meta"].trace_id,
        spec_version=state["meta"].spec_version,
    )

    out = graph.invoke(state)
    result = ProjectState.model_validate(out)

    logger.info(
        "draft_done",
        run_id=result.meta.run_id,
        trace_id=result.meta.trace_id,
        status=result.meta.status,
    )
    return result
