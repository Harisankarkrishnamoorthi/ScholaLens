from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

UserMode = Literal["student", "researcher"]


class ChatMessageResponse(BaseModel):
    id: str
    role: Literal["user", "assistant"]
    content: str
    timestamp: str
    citations: list[str] | None = None
    isMock: bool = False


class ChatSessionResponse(BaseModel):
    id: str
    title: str
    mode: UserMode
    updatedAt: datetime
    messages: list[ChatMessageResponse] = []


class ChatRequest(BaseModel):
    sessionId: str | None = Field(default=None, max_length=64)
    mode: UserMode
    message: str = Field(..., min_length=1, max_length=4000)
    documentIds: list[str] = Field(default_factory=list)


class ChatResponse(BaseModel):
    sessionId: str
    reply: ChatMessageResponse
    isMock: bool = False
