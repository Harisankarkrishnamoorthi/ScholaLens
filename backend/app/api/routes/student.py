from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_student_guest_session_id
from app.db.session import get_db
from app.models.quiz import Quiz, QuizResult
from app.schemas.quiz import (
    QuizGenerateRequest,
    QuizGenerateResponse,
    QuizResultItemSchema,
    QuizSubmitRequest,
    QuizSubmitResponse,
)
from app.services import ai_interface

router = APIRouter(prefix="/api/student/quizzes", tags=["Student Quizzes"])


@router.post(
    "/generate",
    response_model=QuizGenerateResponse,
    summary="Generate MCQ quiz from study materials (AI delegated to Member 3)",
    responses={501: {"description": "AI quiz generation pipeline pending Phase 3 integration."}},
)
def generate_student_quiz(
    payload: QuizGenerateRequest,
    _guest_session_id: Annotated[str, Depends(get_student_guest_session_id)],
) -> QuizGenerateResponse:
    return ai_interface.generate_quiz(
        document_ids=payload.documentIds,
        difficulty=payload.difficulty,
        question_count=payload.questionCount,
    )


@router.post(
    "/submit",
    response_model=QuizSubmitResponse,
    summary="Grade and persist a submitted student MCQ quiz",
)
def submit_student_quiz(
    payload: QuizSubmitRequest,
    db: Annotated[Session, Depends(get_db)],
    guest_session_id: Annotated[str, Depends(get_student_guest_session_id)],
) -> QuizSubmitResponse:
    quiz = db.get(Quiz, payload.quizId)
    if quiz is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quiz not found. Generate and store a quiz before submitting answers.",
        )

    if quiz.guest_session_id and quiz.guest_session_id != guest_session_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to submit answers for this quiz.",
        )

    result_items: list[QuizResultItemSchema] = []
    weak_topics: list[str] = []
    score = 0

    for question in quiz.questions:
        selected = payload.answers.get(question.id, "")
        is_correct = selected == question.correct_option_id
        if is_correct:
            score += 1
        elif question.topic not in weak_topics:
            weak_topics.append(question.topic)

        result_items.append(
            QuizResultItemSchema(
                questionId=question.id,
                selectedOptionId=selected,
                correctOptionId=question.correct_option_id,
                isCorrect=is_correct,
                explanation=question.explanation,
            )
        )

    total = len(quiz.questions)
    percentage = round((score / total) * 100) if total > 0 else 0

    db.add(
        QuizResult(
            quiz_id=quiz.id,
            guest_session_id=guest_session_id,
            answers=payload.answers,
            score=score,
            total=total,
            percentage=percentage,
            weak_topics=weak_topics,
        )
    )
    db.commit()

    return QuizSubmitResponse(
        quizId=quiz.id,
        score=score,
        total=total,
        percentage=percentage,
        results=result_items,
        weakTopics=weak_topics,
        isMock=False,
    )
