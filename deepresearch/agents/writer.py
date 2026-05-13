from __future__ import annotations

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from ..citation import enforce_citations
from ..state import ResearchState


_SYSTEM = """You are the writer in a research loop. You will be given the user's query and a
numbered list of sources. Produce a complete, well-organized answer.

Rules — non-negotiable:
- Every factual claim must end with [n] referencing a source from the list.
- Do not introduce any claim that cannot be traced to a source.
- If sources disagree, say so explicitly and cite both.
- If a part of the question is unanswered by the sources, say "I don't have enough
  evidence to say" rather than guessing.
- Plain prose, no headings unless the answer is genuinely long.

End with:
  ---
  References
  [1] <title or url>
  ...
"""


def writer_node(state: ResearchState) -> dict:
    sources = state.get("sources", [])
    sources_block = "\n\n".join(
        f"[{s.id}] {s.title or '(no title)'} — {s.url}\nquote: {s.quote[:600]}"
        for s in sources
    )
    user = f"Question:\n{state['query']}\n\nSources:\n{sources_block or '(no sources collected)'}"

    llm = ChatAnthropic(model="claude-sonnet-4-6", temperature=0.2, max_tokens=2000)
    resp = llm.invoke([
        SystemMessage(content=_SYSTEM),
        HumanMessage(content=user),
    ])
    answer = enforce_citations(resp.content, sources)
    return {"answer": answer}
