from typing import Literal

from pydantic import BaseModel, Field


class QuizOptionSchema(BaseModel):
    id: str
    text: str


class QuizQuestionSchema(BaseModel):
    id: str
    topic: str
    question: str
    options: list[QuizOptionSchema]
    correctOptionId: str
    explanation: str


class QuizGenerateRequest(BaseModel):
    documentIds: list[str] = Field(default_factory=list)
    difficulty: Literal["beginner", "intermediate", "advanced"] = "intermediate"
    questionCount: int = Field(default=4, ge=1, le=20)


class QuizGenerateResponse(BaseModel):
    quizId: str
    title: str
    questions: list[QuizQuestionSchema]
    isMock: bool = False


class QuizSubmitRequest(BaseModel):
    quizId: str = Field(..., min_length=1, max_length=64)
    answers: dict[str, str] = Field(default_factory=dict)


class QuizResultItemSchema(BaseModel):
    questionId: str
    selectedOptionId: str
    correctOptionId: str
    isCorrect: bool
    explanation: str


class QuizSubmitResponse(BaseModel):
    quizId: str
    score: int
    total: int
    percentage: int
    results: list[QuizResultItemSchema]
    weakTopics: list[str]
    isMock: bool = False
