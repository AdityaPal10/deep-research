from __future__ import annotations

import json

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from ..state import Plan, ResearchState


_SYSTEM = """You are the planning agent of a research loop. Given a query, break it into
3–6 atomic sub-questions that, if all answered, would fully answer the query.

Rules:
- each sub-question should be answerable by a single web search
- prefer specific over vague (good: "what is the EU AI Act's enforcement start date for foundation models?", bad: "EU AI Act details")
- do NOT propose synthesis tasks ("write a summary"); those happen later
- output JSON only, no prose:
  {"sub_questions": ["...", "...", "..."], "rationale": "one sentence"}
"""


def supervisor_node(state: ResearchState) -> dict:
    llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0.0, max_tokens=600)
    resp = llm.invoke([
        SystemMessage(content=_SYSTEM),
        HumanMessage(content=state["query"]),
    ])
    plan = _parse_plan(resp.content)
    return {"plan": plan, "rounds": 0, "sources": []}


def _parse_plan(text: str) -> Plan:
    # tolerant parse — the model sometimes wraps JSON in fences
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        # fallback: treat the whole text as one sub-question
        return Plan(sub_questions=[text.strip()], rationale="unparseable plan, full text used")
    obj = json.loads(text[start : end + 1])
    return Plan(
        sub_questions=[s.strip() for s in obj.get("sub_questions", []) if s.strip()],
        rationale=obj.get("rationale", ""),
    )
