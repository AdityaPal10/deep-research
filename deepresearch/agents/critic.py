from __future__ import annotations

import json

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from ..state import CriticVerdict, ResearchState


_SYSTEM = """You are the critic in a research loop. Given the user's query, the sub-questions
that were planned, and the sources collected so far, decide if we have enough to answer.

Be strict. If a sub-question has zero supporting source or only low-confidence
(< 0.5) sources, mark it as a gap.

Output JSON only:
  {"ready": true|false, "gaps": ["unanswered sub-question", ...], "rationale": "one sentence"}
"""


def critic_node(state: ResearchState) -> dict:
    llm = ChatAnthropic(model="claude-haiku-4-5", temperature=0.0, max_tokens=400)
    plan = state["plan"]
    sources = state.get("sources", [])

    payload = {
        "query": state["query"],
        "sub_questions": plan.sub_questions,
        "sources": [
            {
                "sub_question": s.sub_question,
                "url": s.url,
                "confidence": s.confidence,
                "quote_excerpt": s.quote[:200],
            }
            for s in sources
        ],
    }

    resp = llm.invoke([
        SystemMessage(content=_SYSTEM),
        HumanMessage(content=json.dumps(payload)),
    ])
    verdict = _parse_verdict(resp.content)

    # Force exit if we've looped too many times.
    if state.get("rounds", 0) >= state.get("max_rounds", 3):
        verdict = CriticVerdict(
            ready=True, gaps=verdict.gaps,
            rationale=f"max rounds reached; proceeding with gaps={verdict.gaps}",
        )

    return {"critic_verdict": verdict}


def _parse_verdict(text: str) -> CriticVerdict:
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        return CriticVerdict(ready=True, gaps=[], rationale="unparseable critic output")
    obj = json.loads(text[start : end + 1])
    return CriticVerdict(
        ready=bool(obj.get("ready", False)),
        gaps=[g.strip() for g in obj.get("gaps", []) if g.strip()],
        rationale=obj.get("rationale", ""),
    )
