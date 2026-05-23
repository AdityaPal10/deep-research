from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path

from .state import ResearchState


def langfuse_handler():
    """Return a LangFuse CallbackHandler if env vars are set, else None.

    Lazy-imported so the langfuse dependency is genuinely optional at runtime.
    """
    if not os.environ.get("LANGFUSE_PUBLIC_KEY"):
        return None
    try:
        from langfuse.callback import CallbackHandler
    except ImportError:
        return None
    return CallbackHandler()


def write_local_trace(state: ResearchState, run_id: str | None = None) -> Path:
    run_id = run_id or state.get("run_id") or uuid.uuid4().hex[:10]
    path = Path("runs") / f"{int(time.time())}_{run_id}.trace.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    # state is a TypedDict containing pydantic models — JSON-encode via a custom default
    path.write_text(json.dumps(state, default=_default, indent=2))
    return path


def _default(o):
    if hasattr(o, "model_dump"):
        return o.model_dump()
    raise TypeError(f"cannot serialize {type(o)}")
