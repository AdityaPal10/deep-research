from __future__ import annotations

from typing import Annotated, TypedDict
from operator import add

from pydantic import BaseModel, Field


class Source(BaseModel):
    """A single piece of evidence collected by the researcher.

    `confidence` is the researcher's own estimate (cheap-and-cheerful) of how
    strongly the quote actually supports the sub-question. The writer treats
    anything below 0.4 as soft evidence only.
    """

    id: int
    url: str
    title: str | None = None
    quote: str
    confidence: float = Field(ge=0.0, le=1.0, default=0.7)
    sub_question: str | None = None


class Plan(BaseModel):
    sub_questions: list[str]
    rationale: str = ""


class CriticVerdict(BaseModel):
    ready: bool
    gaps: list[str] = Field(default_factory=list)
    rationale: str = ""


class ResearchState(TypedDict, total=False):
    query: str
    plan: Plan
    sources: Annotated[list[Source], add]   # accumulate across loops
    critic_verdict: CriticVerdict
    answer: str
    rounds: int
    max_rounds: int
    run_id: str
