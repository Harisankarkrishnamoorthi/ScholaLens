"""
End-to-end RAG pipeline (Steps 1-8):
1. Receive user question
2. Identify selected documents (strictly scoped by owner_key + document_ids)
3. Retrieve relevant chunks from vector store
4. Optionally rerank with BM25
5. Build grounded context block with real citation labels
6. Generate document-grounded answer via configured LLM (or honest extractive synthesis)
7. Return verified source citations
8. Return honest insufficient-evidence response when documents do not support an answer
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass

from ai_engine.evidence_verifier import (
    build_verified_citations,
    content_terms,
    has_sufficient_evidence,
)
from ai_engine.llm_service import LLMService
from ai_engine.models import RetrievedChunk
from ai_engine.prompts import (
    RESEARCHER_QA_SYSTEM,
    SIMPLE_EXPLANATION_PROMPT_TEMPLATE,
    STUDENT_QA_SYSTEM,
)
from ai_engine.retriever import SemanticRetriever


@dataclass
class RAGAnswer:
    answer: str
    citations: list[str]
    insufficient_evidence: bool
    used_llm: bool
    latency_ms: float
    retrieved: list[RetrievedChunk]


def format_context(retrieved: list[RetrievedChunk], max_chars: int = 4500) -> str:
    blocks: list[str] = []
    total = 0
    for item in retrieved:
        label = item.chunk.format_citation()
        snippet = f"[{label}]\n{item.chunk.text}"
        if total + len(snippet) > max_chars and blocks:
            break
        blocks.append(snippet)
        total += len(snippet)
    return "\n\n---\n\n".join(blocks)


def _extractive_grounded_answer(
    query: str,
    retrieved: list[RetrievedChunk],
    *,
    mode: str,
) -> str:
    """Honest extractive answer built strictly from retrieved sentences when no LLM is configured."""
    q_terms = content_terms(query)
    scored_sentences: list[tuple[int, str, str]] = []
    seen_texts: set[str] = set()

    for item in retrieved:
        label = item.chunk.format_citation()
        for sent in re.split(r"(?<=[.!?])\s+", item.chunk.text.strip()):
            clean = sent.strip()
            if len(clean) < 25 or clean in seen_texts:
                continue
            seen_texts.add(clean)
            overlap = len(q_terms.intersection(content_terms(clean))) if q_terms else 1
            scored_sentences.append((overlap, clean, label))

    scored_sentences.sort(key=lambda row: row[0], reverse=True)
    selected = scored_sentences[:4]
    if not selected:
        selected = [
            (0, item.chunk.text[:280].strip(), item.chunk.format_citation())
            for item in retrieved[:2]
        ]

    header = (
        "Relevant passages from your study documents:"
        if mode == "student"
        else "Evidence extracted from the selected research papers:"
    )
    bullets = "\n".join(f"- {sent} [{label}]" for _, sent, label in selected)
    note = (
        "\n\n(Extractive RAG mode: configure LLM_PROVIDER, LLM_MODEL, and LLM_API_KEY in "
        "backend/.env to enable synthesized LLM explanations.)"
    )
    return f"{header}\n{bullets}{note}"


def answer_question(
    *,
    query: str,
    mode: str,
    owner_key: str,
    document_ids: list[str] | None,
    retriever: SemanticRetriever,
    llm_service: LLMService,
    top_k: int = 5,
    use_reranking: bool = True,
) -> RAGAnswer:
    started = time.perf_counter()

    retrieved = retriever.retrieve(
        query,
        owner_key=owner_key,
        document_ids=document_ids,
        top_k=top_k,
        use_reranking=use_reranking,
    )

    if not has_sufficient_evidence(query, retrieved):
        latency_ms = round((time.perf_counter() - started) * 1000, 2)
        return RAGAnswer(
            answer=(
                "The uploaded documents selected for this session do not contain sufficient "
                "evidence to answer your question. Please upload relevant material or rephrase "
                "your question to match the selected documents."
            ),
            citations=[],
            insufficient_evidence=True,
            used_llm=False,
            latency_ms=latency_ms,
            retrieved=retrieved,
        )

    citations = build_verified_citations(retrieved)
    context = format_context(retrieved)

    system_prompt = STUDENT_QA_SYSTEM if mode == "student" else RESEARCHER_QA_SYSTEM
    user_prompt = (
        SIMPLE_EXPLANATION_PROMPT_TEMPLATE.format(question=query, context=context)
        if mode == "student"
        else f"Question: {query}\n\nPaper Excerpts:\n{context}"
    )

    llm_output = llm_service.generate(system_prompt=system_prompt, user_prompt=user_prompt)
    if llm_output:
        latency_ms = round((time.perf_counter() - started) * 1000, 2)
        return RAGAnswer(
            answer=llm_output,
            citations=citations,
            insufficient_evidence=False,
            used_llm=True,
            latency_ms=latency_ms,
            retrieved=retrieved,
        )

    extractive = _extractive_grounded_answer(query, retrieved, mode=mode)
    latency_ms = round((time.perf_counter() - started) * 1000, 2)
    return RAGAnswer(
        answer=extractive,
        citations=citations,
        insufficient_evidence=False,
        used_llm=False,
        latency_ms=latency_ms,
        retrieved=retrieved,
    )
