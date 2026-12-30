"""
AI / RAG Service Integration Layer (Phase 3).

Connects Member 2's FastAPI backend routes to the shared `ai_engine/` package.
Enforces strict ownership scoping on every vector retrieval, quiz generation,
comparison, and gap analysis call.
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

# Ensure repository root is importable so `ai_engine` resolves from backend/.
_REPO_ROOT = str(Path(__file__).resolve().parents[3])
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from ai_engine.document_processor import process_document
from ai_engine.embeddings import EmbeddingService
from ai_engine.llm_service import LLMService
from ai_engine.rag_pipeline import answer_question
from ai_engine.research_ai import (
    compare_papers as engine_compare_papers,
    extract_paper_metadata,
    suggest_research_gaps,
)
from ai_engine.retriever import SemanticRetriever
from ai_engine.student_ai import (
    build_revision_suggestions,
    generate_mcqs,
    summarize_chunks,
)
from ai_engine.vector_store import LocalVectorStore
from app.core.config import get_settings
from app.models.chat import ChatMessage
from app.models.document import Document
from app.models.quiz import Quiz, QuizQuestion
from app.schemas.chat import ChatMessageResponse, ChatResponse
from app.schemas.quiz import QuizGenerateResponse, QuizOptionSchema, QuizQuestionSchema
from app.schemas.research import (
    PaperComparisonRowSchema,
    ResearchCompareResponse,
    ResearchGapItemSchema,
    ResearchGapsResponse,
)

logger = logging.getLogger(__name__)

_EMBEDDING_SERVICE: EmbeddingService | None = None
_VECTOR_STORE: LocalVectorStore | None = None
_LLM_SERVICE: LLMService | None = None


def reset_ai_runtime() -> None:
    """Clear cached AI singletons (useful in tests when env vars change)."""
    global _EMBEDDING_SERVICE, _VECTOR_STORE, _LLM_SERVICE
    _EMBEDDING_SERVICE = None
    _VECTOR_STORE = None
    _LLM_SERVICE = None


def get_ai_runtime() -> tuple[EmbeddingService, LocalVectorStore, SemanticRetriever, LLMService]:
    global _EMBEDDING_SERVICE, _VECTOR_STORE, _LLM_SERVICE
    settings = get_settings()

    if _EMBEDDING_SERVICE is None:
        _EMBEDDING_SERVICE = EmbeddingService(
            provider=settings.EMBEDDING_PROVIDER,
            model_name=settings.EMBEDDING_MODEL,
        )
    if _VECTOR_STORE is None:
        _VECTOR_STORE = LocalVectorStore(store_dir=settings.VECTOR_STORE_DIR)
    if _LLM_SERVICE is None:
        _LLM_SERVICE = LLMService(
            provider=settings.LLM_PROVIDER,
            model=settings.LLM_MODEL,
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,
        )

    retriever = SemanticRetriever(
        embedding_service=_EMBEDDING_SERVICE,
        vector_store=_VECTOR_STORE,
    )
    return _EMBEDDING_SERVICE, _VECTOR_STORE, retriever, _LLM_SERVICE


def make_owner_key(
    *,
    mode: str,
    researcher_id: str | None = None,
    guest_session_id: str | None = None,
) -> str:
    if mode == "researcher":
        return f"researcher:{researcher_id or ''}"
    return f"student:{guest_session_id or 'guest-default'}"


def ingest_document(db: Session, doc: Document, *, owner_key: str) -> None:
    """Extract, clean, chunk, embed, and index an uploaded document into the vector store."""
    settings = get_settings()
    embedder, vector_store, _, llm_service = get_ai_runtime()

    try:
        processed = process_document(
            doc.storage_path,
            document_id=doc.id,
            filename=doc.original_filename,
            owner_key=owner_key,
            mode=doc.mode,
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
        )
        doc.page_count = processed.page_count

        if not processed.chunks:
            doc.status = "failed"
            doc.summary = (
                "No extractable text was found. Note: OCR, image, and chart parsing are not "
                "supported in this version."
            )
            db.commit()
            db.refresh(doc)
            return

        embeddings = embedder.embed_texts([chunk.text for chunk in processed.chunks])
        vector_store.add_chunks(processed.chunks, embeddings)

        if doc.mode == "researcher":
            meta = extract_paper_metadata(
                processed.chunks,
                filename=doc.original_filename,
                llm_service=llm_service,
            )
            doc.summary = meta.summary
            doc.methodology = meta.methodology
            doc.findings = meta.findings
            doc.limitations = meta.limitations
            doc.year = meta.year
        else:
            doc.summary = summarize_chunks(processed.chunks, llm_service=llm_service)

        doc.status = "indexed"
        db.commit()
        db.refresh(doc)
    except Exception as exc:
        logger.exception("Document ingestion failed for %s: %s", doc.id, exc)
        doc.status = "failed"
        doc.summary = "Document text extraction failed. Please upload a valid text-based file."
        db.commit()
        db.refresh(doc)


def delete_document_vectors(document_id: str) -> None:
    _, vector_store, _, _ = get_ai_runtime()
    vector_store.delete_document(document_id)


def generate_chat_reply(
    *,
    db: Session,
    session_id: str,
    mode: str,
    message: str,
    owner_key: str,
    document_ids: list[str],
) -> ChatResponse:
    settings = get_settings()
    _, _, retriever, llm_service = get_ai_runtime()

    rag = answer_question(
        query=message,
        mode=mode,
        owner_key=owner_key,
        document_ids=document_ids or None,
        retriever=retriever,
        llm_service=llm_service,
        top_k=settings.RAG_TOP_K,
        use_reranking=True,
    )

    assistant_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=rag.answer,
        citations=rag.citations or None,
        is_mock=False,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return ChatResponse(
        sessionId=session_id,
        reply=ChatMessageResponse(
            id=assistant_msg.id,
            role="assistant",
            content=assistant_msg.content,
            timestamp=assistant_msg.created_at.strftime("%I:%M %p"),
            citations=assistant_msg.citations,
            isMock=False,
        ),
        isMock=False,
    )


def generate_quiz(
    *,
    db: Session,
    guest_session_id: str,
    document_ids: list[str],
    difficulty: str,
    question_count: int,
) -> QuizGenerateResponse:
    _, vector_store, _, llm_service = get_ai_runtime()
    owner_key = make_owner_key(mode="student", guest_session_id=guest_session_id)
    chunks = vector_store.get_chunks_for_owner(
        owner_key=owner_key,
        document_ids=document_ids or None,
    )
    if not chunks:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please upload and index at least one study document before generating a quiz.",
        )

    try:
        raw_questions, used_llm = generate_mcqs(
            chunks,
            difficulty=difficulty,
            question_count=question_count,
            llm_service=llm_service,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    quiz_id = f"quiz-{uuid4().hex[:12]}"
    mode_label = "AI Quiz" if used_llm else "Extractive Quiz"
    quiz = Quiz(
        id=quiz_id,
        title=f"{mode_label} ({difficulty})",
        difficulty=difficulty,
        document_ids=document_ids,
        guest_session_id=guest_session_id,
    )
    db.add(quiz)
    db.flush()

    response_questions: list[QuizQuestionSchema] = []
    for idx, q in enumerate(raw_questions):
        qq = QuizQuestion(
            id=q["id"],
            quiz_id=quiz.id,
            topic=q["topic"],
            question=q["question"],
            options=q["options"],
            correct_option_id=q["correctOptionId"],
            explanation=q["explanation"],
            order_index=idx,
        )
        db.add(qq)
        response_questions.append(
            QuizQuestionSchema(
                id=qq.id,
                topic=qq.topic,
                question=qq.question,
                options=[QuizOptionSchema(**o) for o in q["options"]],
                correctOptionId=qq.correct_option_id,
                explanation=qq.explanation,
            )
        )

    db.commit()
    return QuizGenerateResponse(
        quizId=quiz.id,
        title=quiz.title,
        questions=response_questions,
        isMock=False,
    )


def get_revision_suggestions(*, percentage: int, weak_topics: list[str]) -> list[dict]:
    return build_revision_suggestions(percentage=percentage, weak_topics=weak_topics)


def _load_researcher_papers(
    db: Session,
    researcher_id: str,
    document_ids: list[str],
) -> list[dict]:
    stmt = select(Document).where(
        Document.mode == "researcher",
        Document.owner_researcher_id == researcher_id,
    )
    if document_ids:
        stmt = stmt.where(Document.id.in_(document_ids))
    docs = db.scalars(stmt.order_by(Document.uploaded_at.desc())).all()
    return [
        {
            "id": d.id,
            "name": d.original_filename,
            "authors": d.authors,
            "year": d.year,
            "venue": d.venue,
            "methodology": d.methodology,
            "findings": d.findings,
            "limitations": d.limitations,
        }
        for d in docs
    ]


def compare_research_papers(
    *,
    db: Session,
    researcher_id: str,
    document_ids: list[str],
) -> ResearchCompareResponse:
    _, _, _, llm_service = get_ai_runtime()
    papers = _load_researcher_papers(db, researcher_id, document_ids)
    result = engine_compare_papers(papers, llm_service=llm_service)
    return ResearchCompareResponse(
        methodologyComparison=result["methodologyComparison"],
        findingsComparison=result["findingsComparison"],
        limitationsAnalysis=result["limitationsAnalysis"],
        literatureSurvey=[PaperComparisonRowSchema(**row) for row in result["literatureSurvey"]],
        isMock=False,
    )


def analyze_research_gaps(
    *,
    db: Session,
    researcher_id: str,
    document_ids: list[str],
) -> ResearchGapsResponse:
    _, _, _, llm_service = get_ai_runtime()
    papers = _load_researcher_papers(db, researcher_id, document_ids)
    result = suggest_research_gaps(papers, llm_service=llm_service)
    return ResearchGapsResponse(
        summary=result["summary"],
        gaps=[ResearchGapItemSchema(**g) for g in result["gaps"]],
        isMock=False,
    )
