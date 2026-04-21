from __future__ import annotations

from dataclasses import dataclass

import arxiv


@dataclass
class Paper:
    arxiv_id: str
    title: str
    abstract: str
    url: str
    published: str
    authors: list[str]


def arxiv_search(query: str, k: int = 5) -> list[Paper]:
    search = arxiv.Search(
        query=query, max_results=k, sort_by=arxiv.SortCriterion.Relevance,
    )
    out: list[Paper] = []
    for r in search.results():
        out.append(
            Paper(
                arxiv_id=r.entry_id.split("/")[-1],
                title=r.title.strip(),
                abstract=r.summary.strip(),
                url=r.entry_id,
                published=r.published.date().isoformat() if r.published else "",
                authors=[a.name for a in r.authors[:5]],
            )
        )
    return out
