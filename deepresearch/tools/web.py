from __future__ import annotations

import os
from dataclasses import dataclass

from tavily import TavilyClient


@dataclass
class WebResult:
    url: str
    title: str
    snippet: str


def web_search(query: str, k: int = 5) -> list[WebResult]:
    """Tavily search. We pick tavily over serpapi because the snippets are
    longer and tend to be the actual answer rather than nav chrome."""
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        raise RuntimeError("TAVILY_API_KEY not set")
    cli = TavilyClient(api_key=api_key)
    resp = cli.search(query=query, max_results=k, search_depth="advanced")
    return [
        WebResult(
            url=r["url"],
            title=r.get("title", ""),
            snippet=r.get("content", "")[:1200],
        )
        for r in resp.get("results", [])
    ]
