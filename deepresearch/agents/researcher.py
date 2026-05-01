from __future__ import annotations

from itertools import count

from ..state import ResearchState, Source
from ..tools import web_search, fetch_url


_ID = count(1)


def researcher_node(state: ResearchState) -> dict:
    """For each sub-question, do one web round and a fetch on the top result.

    Deliberately simple. Two failure modes I traded off:
    - More tool calls per sub-question raises latency a lot (researcher is the
      hot path). One web + one fetch is the elbow.
    - Researcher returning no sources at all is fine — the critic loop will
      surface the gap.
    """
    sources: list[Source] = []
    questions = state.get("critic_verdict").gaps if state.get("critic_verdict") else state["plan"].sub_questions

    for q in questions:
        try:
            results = web_search(q, k=4)
        except Exception:
            continue
        if not results:
            continue
        top = results[0]
        body = ""
        try:
            body = fetch_url(top.url).text[:2000]
        except Exception:
            body = top.snippet

        # heuristic confidence: longer snippet match → more confident.
        conf = 0.55 + min(0.40, len(body) / 5000)
        sources.append(
            Source(
                id=next(_ID),
                url=top.url,
                title=top.title or None,
                quote=body[:1200],
                confidence=round(conf, 2),
                sub_question=q,
            )
        )

    return {"sources": sources, "rounds": state.get("rounds", 0) + 1}
