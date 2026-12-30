"""
AI / RAG Service Interface — Member 3 Integration Boundary (Phase 3).

Phase 2 intentionally does NOT implement embeddings, LLM calls, OCR, or fake AI answers.
Member 3 should replace the bodies of these functions with the real RAG pipeline
while preserving their signatures and Pydantic return schemas.
"""
from fastapi import HTTPException, status

from app.schemas.chat import ChatResponse
from app.schemas.quiz import QuizGenerateResponse
from app.schemas.research import ResearchCompareResponse, ResearchGapsResponse


def _not_implemented(feature: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail=(
            f"{feature} is not implemented in Phase 2 (Backend & Database). "
            "Connect Member 3's AI/RAG pipeline in app/services/ai_interface.py."
        ),
    )


def generate_chat_reply(
    *,
    session_id: str,
    mode: str,
    message: str,
    document_ids: list[str],
) -> ChatResponse:
    raise _not_implemented("Multi-document AI chat reply generation")


def generate_quiz(
    *,
    document_ids: list[str],
    difficulty: str,
    question_count: int,
) -> QuizGenerateResponse:
    raise _not_implemented("AI MCQ quiz generation")


def compare_research_papers(*, document_ids: list[str]) -> ResearchCompareResponse:
    raise _not_implemented("Cross-paper methodology/findings comparison")


def analyze_research_gaps(*, document_ids: list[str]) -> ResearchGapsResponse:
    raise _not_implemented("AI research gap analysis")
