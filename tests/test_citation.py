from deepresearch.citation import enforce_citations
from deepresearch.state import Source


def _src(i):
    return Source(id=i, url=f"https://example.com/{i}", quote="...", confidence=0.8)


def test_strips_invalid_citation():
    answer = "The sky is blue [9]. The grass is green [1]."
    out = enforce_citations(answer, [_src(1)])
    assert "[9]" not in out
    assert "[1]" in out


def test_marks_uncited_lines():
    answer = "A claim with no source.\nAnother claim [1]."
    out = enforce_citations(answer, [_src(1)])
    assert "_(uncited)_" in out.splitlines()[0]
    assert "_(uncited)_" not in out.splitlines()[1]
