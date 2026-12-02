from dataclasses import dataclass


@dataclass(frozen=True)
class NewsDraft:
    news_id: int
    title: str
    text: str
    url: str
    source: str


@dataclass(frozen=True)
class Analysis:
    topic: str
    cs2_relevance: str
    importance: str
    credibility: str
    has_confirmation: bool
    decision_reason: str
    post_text: str
