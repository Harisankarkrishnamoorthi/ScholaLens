from pathlib import Path

from ai_engine.document_processor import process_document
from ai_engine.embeddings import EmbeddingService
from ai_engine.evaluation import EvalCase, run_evaluation
from ai_engine.llm_service import LLMService
from ai_engine.retriever import SemanticRetriever
from ai_engine.vector_store import LocalVectorStore


def test_rag_evaluation_harness_reports_real_metrics(tmp_path: Path):
    doc1 = tmp_path / "neural_networks.txt"
    doc1.write_text(
        "Backpropagation calculates gradients using the chain rule of calculus. "
        "ReLU activation functions prevent vanishing gradients in deep neural networks. "
        "Gradient descent optimizes model weights to minimize loss error.",
        encoding="utf-8",
    )
    doc2 = tmp_path / "database_normalization.txt"
    doc2.write_text(
        "Database normalization reduces redundancy and eliminates update anomalies. "
        "Third normal form removes transitive dependencies among non-key attributes. "
        "Boyce Codd normal form enforces determinant superkeys for functional dependencies.",
        encoding="utf-8",
    )

    embedder = EmbeddingService(provider="hashing")
    store = LocalVectorStore(store_dir=tmp_path / "vec_store")
    for doc_id, path in [("doc-nn", doc1), ("doc-db", doc2)]:
        processed = process_document(
            path,
            document_id=doc_id,
            filename=path.name,
            owner_key="student:eval",
            mode="student",
        )
        vecs = embedder.embed_texts([c.text for c in processed.chunks])
        store.add_chunks(processed.chunks, vecs)

    retriever = SemanticRetriever(embedding_service=embedder, vector_store=store)
    llm = LLMService(provider="none")

    report = run_evaluation(
        cases=[
            EvalCase(
                query="How does backpropagation calculate gradients?",
                expected_doc_id="doc-nn",
                expected_keywords=["chain rule", "gradients"],
            ),
            EvalCase(
                query="What does third normal form remove in databases?",
                expected_doc_id="doc-db",
                expected_keywords=["transitive", "dependencies"],
            ),
            EvalCase(
                query="Explain medieval Viking shipbuilding techniques in Greenland.",
                expected_doc_id=None,
                expected_keywords=[],
                expect_insufficient=True,
            ),
        ],
        owner_key="student:eval",
        retriever=retriever,
        llm_service=llm,
    )

    assert report["retrieval_hit_rate"] == 1.0
    assert report["citation_accuracy"] == 1.0
    assert report["insufficient_evidence_accuracy"] == 1.0
    assert report["avg_keyword_coverage"] == 1.0
    assert report["avg_latency_ms"] >= 0.0
    assert report["llm_configured"] is False
