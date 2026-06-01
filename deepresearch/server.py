from __future__ import annotations

import json

from fastapi import FastAPI
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from .graph import build_graph
from .tracing import langfuse_handler


class ResearchRequest(BaseModel):
    query: str
    max_rounds: int = 3


def build_app() -> FastAPI:
    app = FastAPI(title="deep-research")
    graph = build_graph()

    @app.get("/healthz")
    def healthz():
        return {"ok": True}

    @app.post("/research")
    async def research(req: ResearchRequest):
        async def event_stream():
            cfg = {"callbacks": [h] for h in [langfuse_handler()] if h is not None}
            initial = {"query": req.query, "max_rounds": req.max_rounds}
            async for chunk in graph.astream(initial, config=cfg):
                yield {"data": json.dumps({k: _safe(v) for k, v in chunk.items()})}
            final = await graph.ainvoke(initial, config=cfg)
            yield {"event": "answer", "data": json.dumps({"answer": final.get("answer", "")})}

        return EventSourceResponse(event_stream())

    return app


def _safe(v):
    if hasattr(v, "model_dump"):
        return v.model_dump()
    if isinstance(v, list):
        return [_safe(x) for x in v]
    if isinstance(v, dict):
        return {k: _safe(x) for k, x in v.items()}
    return v
