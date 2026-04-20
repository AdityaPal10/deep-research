from __future__ import annotations

from dataclasses import dataclass

import httpx
from readability import Document


@dataclass
class FetchResult:
    url: str
    title: str | None
    text: str


def fetch_url(url: str, timeout: float = 10.0) -> FetchResult:
    """Pull a URL and run readability to strip nav/ads. Returns plain text."""
    with httpx.Client(follow_redirects=True, timeout=timeout, headers={"User-Agent": _UA}) as cli:
        r = cli.get(url)
        r.raise_for_status()
        doc = Document(r.text)
        # readability gives back HTML; we strip very simply.
        from html.parser import HTMLParser

        class _Stripper(HTMLParser):
            def __init__(self):
                super().__init__()
                self.bits: list[str] = []
            def handle_data(self, data):
                self.bits.append(data)

        p = _Stripper()
        p.feed(doc.summary())
        text = " ".join("".join(p.bits).split())
        return FetchResult(url=url, title=doc.title(), text=text)


_UA = (
    "Mozilla/5.0 (compatible; deep-research/0.5; +https://github.com/AdityaPal10/deep-research)"
)
