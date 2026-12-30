"""
Evidence & citation verification.

Ensures every returned citation maps strictly to a real retrieved chunk,
and flags low-evidence queries so the pipeline returns an honest
insufficient-evidence message instead of fabricating answers.
"""
from __future__ import annotations

import re

from ai_engine.models import RetrievedChunk

STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "what", "when", "where",
    "which", "how", "why", "are", "was", "were", "have", "has", "had", "into",
    "about", "your", "their", "there", "please", "explain", "tell", "give", "can",
    "you", "does", "did", "show", "list", "compare", "summarize", "summary",
}


def content_terms(text: str) -> set[str]:
    return {
        tok
        for tok in re.findall(r"[a-zA-Z0-9]{3,}", text.lower())
        if tok not in STOPWORDS
    }


def has_sufficient_evidence(
    query: str,
    retrieved: list[RetrievedChunk],
    *,
    min_score: float = 0.08,
) -> bool:
    if not retrieved:
        return False

    top_score = max(item.effective_score for item in retrieved)
    if top_score < min_score:
        return False

    q_terms = content_terms(query)
    if not q_terms:
        # Generic queries like "summarize my notes" are valid when chunks exist.
        return True

    combined_chunk_terms: set[str] = set()
    for item in retrieved:
        combined_chunk_terms.update(content_terms(item.chunk.text))

    overlap = q_terms.intersection(combined_chunk_terms)
    return len(overlap) > 0 or top_score >= 0.25


def build_verified_citations(retrieved: list[RetrievedChunk], max_citations: int = 5) -> list[str]:
    """Return deduplicated citations formatted solely from actual retrieved chunks."""
    seen: set[str] = set()
    citations: list[str] = []
    for item in retrieved:
        label = item.chunk.format_citation()
        if label not in seen:
            seen.add(label)
            citations.append(label)
        if len(citations) >= max_citations:
            break
    return citations


def filter_valid_citations(
    candidate_citations: list[str],
    retrieved: list[RetrievedChunk],
) -> list[str]:
    """Drop any citation not backed by an actual retrieved chunk."""
    allowed = {item.chunk.format_citation() for item in retrieved}
    return [c for c in candidate_citations if c in allowed]
