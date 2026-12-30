from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_optional_researcher, get_student_guest_session_id
from app.db.session import get_db
from app.models.chat import ChatMessage, ChatSession
from app.models.researcher import Researcher
from app.schemas.chat import (
    ChatMessageResponse,
    ChatRequest,
    ChatResponse,
    ChatSessionResponse,
    UserMode,
)
from app.services import ai_interface

router = APIRouter(prefix="/api/chat", tags=["Chat"])


def _to_message_response(msg: ChatMessage) -> ChatMessageResponse:
    return ChatMessageResponse(
        id=msg.id,
        role=msg.role,  # type: ignore[arg-type]
        content=msg.content,
        timestamp=msg.created_at.strftime("%I:%M %p"),
        citations=msg.citations,
        isMock=msg.is_mock,
    )


def _assert_session_access(
    session_obj: ChatSession,
    researcher: Researcher | None,
    guest_session_id: str,
) -> None:
    if session_obj.mode == "researcher":
        if researcher is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Researcher authentication is required.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if session_obj.owner_researcher_id != researcher.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this chat session.",
            )
    elif session_obj.guest_session_id != guest_session_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this chat session.",
        )


@router.get(
    "/sessions",
    response_model=list[ChatSessionResponse],
    summary="List chat sessions for the current student session or researcher",
)
def list_chat_sessions(
    mode: Annotated[UserMode, Query(...)],
    db: Annotated[Session, Depends(get_db)],
    researcher: Annotated[Researcher | None, Depends(get_optional_researcher)],
    guest_session_id: Annotated[str, Depends(get_student_guest_session_id)],
) -> list[ChatSessionResponse]:
    if mode == "researcher" and researcher is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Researcher authentication is required to list researcher chat sessions.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    stmt = select(ChatSession).where(ChatSession.mode == mode)
    if mode == "researcher" and researcher is not None:
        stmt = stmt.where(ChatSession.owner_researcher_id == researcher.id)
    else:
        stmt = stmt.where(ChatSession.guest_session_id == guest_session_id)

    sessions = db.scalars(stmt.order_by(ChatSession.updated_at.desc())).all()
    return [
        ChatSessionResponse(
            id=sess.id,
            title=sess.title,
            mode=sess.mode,  # type: ignore[arg-type]
            updatedAt=sess.updated_at,
            messages=[_to_message_response(m) for m in sess.messages],
        )
        for sess in sessions
    ]


@router.get(
    "/sessions/{session_id}/messages",
    response_model=list[ChatMessageResponse],
    summary="List messages in a specific chat session",
)
def list_session_messages(
    session_id: str,
    db: Annotated[Session, Depends(get_db)],
    researcher: Annotated[Researcher | None, Depends(get_optional_researcher)],
    guest_session_id: Annotated[str, Depends(get_student_guest_session_id)],
) -> list[ChatMessageResponse]:
    session_obj = db.get(ChatSession, session_id)
    if session_obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found.",
        )

    _assert_session_access(session_obj, researcher, guest_session_id)
    return [_to_message_response(m) for m in session_obj.messages]


@router.post(
    "",
    response_model=ChatResponse,
    summary="Send a multi-document chat prompt (AI reply delegated to Member 3)",
    responses={501: {"description": "AI/RAG chat pipeline pending Phase 3 integration."}},
)
def send_chat(
    payload: ChatRequest,
    db: Annotated[Session, Depends(get_db)],
    researcher: Annotated[Researcher | None, Depends(get_optional_researcher)],
    guest_session_id: Annotated[str, Depends(get_student_guest_session_id)],
) -> ChatResponse:
    if payload.mode == "researcher" and researcher is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Researcher authentication is required for researcher chat.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    session_obj = db.get(ChatSession, payload.sessionId) if payload.sessionId else None
    if session_obj is not None:
        _assert_session_access(session_obj, researcher, guest_session_id)
    else:
        title = payload.message.strip()[:48] + ("…" if len(payload.message.strip()) > 48 else "")
        session_obj = ChatSession(
            id=payload.sessionId or None,
            title=title or "New Conversation",
            mode=payload.mode,
            owner_researcher_id=researcher.id if payload.mode == "researcher" and researcher else None,
            guest_session_id=guest_session_id if payload.mode == "student" else None,
        )
        db.add(session_obj)
        db.flush()

    db.add(
        ChatMessage(
            session_id=session_obj.id,
            role="user",
            content=payload.message.strip(),
            is_mock=False,
        )
    )
    db.commit()

    owner_key = ai_interface.make_owner_key(
        mode=payload.mode,
        researcher_id=researcher.id if payload.mode == "researcher" and researcher else None,
        guest_session_id=guest_session_id if payload.mode == "student" else None,
    )
    return ai_interface.generate_chat_reply(
        db=db,
        session_id=session_obj.id,
        mode=payload.mode,
        message=payload.message,
        owner_key=owner_key,
        document_ids=payload.documentIds,
    )
