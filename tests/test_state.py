from deepresearch.state import Source, Plan, CriticVerdict


def test_source_confidence_clamped():
    import pytest
    with pytest.raises(Exception):
        Source(id=1, url="x", quote="x", confidence=1.5)


def test_plan_roundtrip():
    p = Plan(sub_questions=["a", "b"], rationale="r")
    assert p.sub_questions == ["a", "b"]


def test_verdict_defaults():
    v = CriticVerdict(ready=True)
    assert v.gaps == []
    assert v.rationale == ""
