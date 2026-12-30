from typing import Annotated

import jwt
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.researcher import Researcher
from app.models.user_session import UserSession

bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized(detail: str = "Authentication required.") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_auth_context(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> tuple[Researcher, str]:
    """Validate JWT signature, expiry, revocation status, and active researcher account."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized("Missing or invalid Authorization header.")

    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError as exc:
        raise _unauthorized("Access token has expired.") from exc
    except jwt.InvalidTokenError as exc:
        raise _unauthorized("Invalid access token.") from exc

    researcher_id = payload.get("sub")
    jti = payload.get("jti")
    if not researcher_id or not jti:
        raise _unauthorized("Invalid token payload.")

    session_row = db.scalar(select(UserSession).where(UserSession.token_jti == jti))
    if session_row is None or session_row.is_revoked:
        raise _unauthorized("Session has been revoked or logged out.")

    researcher = db.get(Researcher, researcher_id)
    if researcher is None or not researcher.is_active:
        raise _unauthorized("Account not found or inactive.")

    return researcher, jti


def get_current_researcher(
    ctx: Annotated[tuple[Researcher, str], Depends(get_auth_context)],
) -> Researcher:
    researcher, _ = ctx
    if researcher.role != "researcher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Researcher role is required to access this resource.",
        )
    return researcher


def get_optional_researcher(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> Researcher | None:
    if credentials is None:
        return None
    researcher, _ = get_auth_context(credentials, db)
    return researcher


def get_student_guest_session_id(
    x_guest_session_id: Annotated[str | None, Header(alias="X-Guest-Session-Id")] = None,
    db: Session = Depends(get_db),
) -> str:
    """Resolve and record an anonymous Student Mode guest session identifier."""
    guest_id = (x_guest_session_id or "guest-default").strip()
    if len(guest_id) > 128:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Guest-Session-Id header is too long.",
        )

    existing = db.scalar(
        select(UserSession).where(
            UserSession.session_type == "student_guest",
            UserSession.guest_session_id == guest_id,
        )
    )
    if existing is None:
        db.add(
            UserSession(
                session_type="student_guest",
                guest_session_id=guest_id,
                is_revoked=False,
            )
        )
        db.commit()

    return guest_id
