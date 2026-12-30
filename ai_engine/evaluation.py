"""
AI/RAG evaluation harness measuring REAL runtime metrics:
- Retrieval hit rate (did top-k contain the expected source document?)
- Answer keyword coverage (actual token overlap with expected key concepts)
- Citation validity rate (do 100% of citations match real retrieved chunks?)
- MCQ structural validity rate
- Average response latency (ms)
"""
from __future__ import annotations

import time
from dataclasses import dataclass

from ai_engine.evidence_verifier import content_terms
from ai_engine.llm_service import LLMService
from ai_engine.rag_pipeline import answer_question
from ai_engine.retriever import SemanticRetriever
from ai_engine.student_ai import generate_mcqs


@dataclass
class EvalCase:
    query: str
    expected_doc_id: str | None
    expected_keywords: list[str]
    expect_insufficient: bool = False


def run_evaluation(
    *,
    cases: list[EvalCase],
    owner_key: str,
    retriever: SemanticRetriever,
    llm_service: LLMService,
) -> dict:
    retrieval_hits = 0
    retrieval_total = 0
    answer_scores: list[float] = []
    valid_citation_cases = 0
    insufficient_correct = 0
    insufficient_total = 0
    latencies_ms: list[float] = []

    details: list[dict] = []

    for case in cases:
        t0 = time.perf_counter()
        result = answer_question(
            query=case.query,
            mode="student",
            owner_key=owner_key,
            document_ids=None,
            retriever=retriever,
            llm_service=llm_service,
            top_k=4,
            use_reranking=True,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000
        latencies_ms.append(elapsed_ms)

        allowed_labels = {item.chunk.format_citation() for item in result.retrieved}
        citations_valid = all(c in allowed_labels for c in result.citations)
        if citations_valid:
            valid_citation_cases += 1

        if case.expect_insufficient:
            insufficient_total += 1
            if result.insufficient_evidence:
                insufficient_correct += 1
            details.append(
                {
                    "query": case.query,
                    "insufficient_detected": result.insufficient_evidence,
                    "citations_valid": citations_valid,
                    "latency_ms": round(elapsed_ms, 2),
                }
            )
            continue

        hit = any(item.chunk.document_id == case.expected_doc_id for item in result.retrieved)
        retrieval_total += 1
        if hit:
            retrieval_hits += 1

        ans_terms = content_terms(result.answer)
        expected_terms = [kw.lower() for kw in case.expected_keywords]
        kw_hits = sum(1 for kw in expected_terms if kw in result.answer.lower() or kw in ans_terms)
        kw_score = (kw_hits / len(expected_terms)) if expected_terms else 1.0
        answer_scores.append(kw_score)

        details.append(
            {
                "query": case.query,
                "retrieval_hit": hit,
                "keyword_coverage": round(kw_score, 2),
                "citations_valid": citations_valid,
                "citation_count": len(result.citations),
                "latency_ms": round(elapsed_ms, 2),
            }
        )

    # Check MCQ generation validity if chunks exist.
    owner_chunks = retriever.vector_store.get_chunks_for_owner(owner_key=owner_key)
    mcq_valid = False
    mcq_count = 0
    if owner_chunks:
        try:
            qs, _ = generate_mcqs(
                owner_chunks,
                difficulty="intermediate",
                question_count=3,
                llm_service=llm_service,
            )
            mcq_count = len(qs)
            mcq_valid = all(
                q.get("question")
                and len(q.get("options", [])) >= 4
                and q.get("correctOptionId") in {o["id"] for o in q.get("options", [])}
                for q in qs
            )
        except ValueError:
            mcq_valid = False

    n = max(len(cases), 1)
    return {
        "total_cases": len(cases),
        "retrieval_hit_rate": round(retrieval_hits / retrieval_total, 2) if retrieval_total else 0.0,
        "avg_keyword_coverage": round(sum(answer_scores) / len(answer_scores), 2) if answer_scores else 0.0,
        "citation_accuracy": round(valid_citation_cases / n, 2),
        "insufficient_evidence_accuracy": (
            round(insufficient_correct / insufficient_total, 2) if insufficient_total else None
        ),
        "mcq_generated_count": mcq_count,
        "mcq_structure_valid": mcq_valid,
        "avg_latency_ms": round(sum(latencies_ms) / n, 2),
        "vector_backend": retriever.vector_store.backend,
        "embedding_provider": retriever.embedding_service.active_provider,
        "llm_configured": llm_service.is_configured,
        "details": details,
    }
