"""Optional lexical reranking using BM25 blended with vector similarity."""
from __future__ import annotations

import re

from ai_engine.models import RetrievedChunk


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9]{2,}", text.lower())


def rerank_chunks(
    query: str,
    candidates: list[RetrievedChunk],
    *,
    top_k: int = 5,
    alpha: float = 0.65,
) -> list[RetrievedChunk]:
    """Blend vector similarity (alpha) with normalized BM25 score (1 - alpha)."""
    if not candidates:
        return []
    if len(candidates) <= 1:
        candidates[0].rerank_score = candidates[0].score
        return candidates

    query_tokens = _tokenize(query)
    if not query_tokens:
        return candidates[:top_k]

    corpus = [_tokenize(item.chunk.text) for item in candidates]
    try:
        from rank_bm25 import BM25Okapi

        bm25 = BM25Okapi(corpus)
        bm25_scores = bm25.get_scores(query_tokens)
        max_bm25 = float(max(bm25_scores)) if len(bm25_scores) else 0.0
    except ImportError:
        # Lightweight keyword-overlap fallback if rank-bm25 isn't installed.
        q_set = set(query_tokens)
        bm25_scores = [len(q_set.intersection(doc_tokens)) for doc_tokens in corpus]
        max_bm25 = float(max(bm25_scores)) if bm25_scores else 0.0

    for item, raw_bm25 in zip(candidates, bm25_scores):
        norm_bm25 = float(raw_bm25) / max_bm25 if max_bm25 > 0 else 0.0
        item.rerank_score = round(alpha * item.score + (1.0 - alpha) * norm_bm25, 4)

    ranked = sorted(candidates, key=lambda c: c.effective_score, reverse=True)
    return ranked[:top_k]
