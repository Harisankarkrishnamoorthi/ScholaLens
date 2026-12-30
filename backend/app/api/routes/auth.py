from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_auth_context, get_current_researcher
from app.db.session import get_db
from app.models.researcher import Researcher
from app.schemas.auth import (
    AuthResponse,
    LogoutResponse,
    ResearcherLoginRequest,
    ResearcherProfileResponse,
    ResearcherRegisterRequest,
)
from app.services.auth_service import (
    login_researcher,
    register_researcher,
    revoke_session_token,
    to_profile,
)

router = APIRouter(prefix="/api/auth/researcher", tags=["Researcher Auth"])


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new researcher account",
)
def register(
    payload: ResearcherRegisterRequest,
    db: Annotated[Session, Depends(get_db)],
) -> AuthResponse:
    return register_researcher(db, payload)


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Authenticate a researcher and issue a JWT token",
)
def login(
    payload: ResearcherLoginRequest,
    db: Annotated[Session, Depends(get_db)],
) -> AuthResponse:
    return login_researcher(db, payload)


@router.post(
    "/logout",
    response_model=LogoutResponse,
    summary="Revoke the active researcher JWT session",
)
def logout(
    ctx: Annotated[tuple[Researcher, str], Depends(get_auth_context)],
    db: Annotated[Session, Depends(get_db)],
) -> LogoutResponse:
    _, token_jti = ctx
    revoke_session_token(db, token_jti)
    return LogoutResponse(message="Logged out successfully. Token revoked.")


@router.get(
    "/me",
    response_model=ResearcherProfileResponse,
    summary="Get the authenticated researcher profile",
)
def me(
    researcher: Annotated[Researcher, Depends(get_current_researcher)],
) -> ResearcherProfileResponse:
    return to_profile(researcher)
