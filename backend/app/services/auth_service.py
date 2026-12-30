from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.researcher import Researcher
from app.models.user_session import UserSession
from app.schemas.auth import (
    AuthResponse,
    ResearcherLoginRequest,
    ResearcherProfileResponse,
    ResearcherRegisterRequest,
)


def to_profile(researcher: Researcher) -> ResearcherProfileResponse:
    return ResearcherProfileResponse(
        id=researcher.id,
        fullName=researcher.full_name,
        email=researcher.email,
        institutionName=researcher.institution_name,
        department=researcher.department,
        researchArea=researcher.research_area,
        role=researcher.role,
        createdAt=researcher.created_at,
    )


def _issue_session(db: Session, researcher: Researcher, message: str) -> AuthResponse:
    token, jti, expires_at = create_access_token(
        subject=researcher.id,
        role=researcher.role,
    )
    user_session = UserSession(
        session_type="researcher",
        researcher_id=researcher.id,
        token_jti=jti,
        expires_at=expires_at,
        is_revoked=False,
    )
    db.add(user_session)
    db.commit()
    db.refresh(researcher)

    return AuthResponse(
        token=token,
        expiresAt=expires_at,
        user=to_profile(researcher),
        isMock=False,
        message=message,
    )


def register_researcher(db: Session, payload: ResearcherRegisterRequest) -> AuthResponse:
    existing = db.scalar(select(Researcher).where(Researcher.email == payload.email))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A researcher account with this email already exists.",
        )

    researcher = Researcher(
        full_name=payload.fullName,
        email=payload.email,
        institution_name=payload.institutionName,
        department=payload.department,
        research_area=payload.researchArea,
        password_hash=hash_password(payload.password),
        role="researcher",
        is_active=True,
    )
    db.add(researcher)
    db.flush()

    return _issue_session(db, researcher, "Researcher registration successful.")


def login_researcher(db: Session, payload: ResearcherLoginRequest) -> AuthResponse:
    researcher = db.scalar(select(Researcher).where(Researcher.email == payload.email))
    if researcher is None or not verify_password(payload.password, researcher.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not researcher.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This researcher account is inactive.",
        )

    return _issue_session(db, researcher, "Researcher login successful.")


def revoke_session_token(db: Session, token_jti: str) -> None:
    session_row = db.scalar(
        select(UserSession).where(UserSession.token_jti == token_jti)
    )
    if session_row is not None and not session_row.is_revoked:
        session_row.is_revoked = True
        session_row.revoked_at = datetime.now(timezone.utc)
        db.commit()
