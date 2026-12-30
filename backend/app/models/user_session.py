from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class UserSession(Base):
    """Tracks both authenticated researcher JWT sessions (for logout revocation)
    and anonymous Student guest sessions.
    """

    __tablename__ = "user_sessions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: f"us-{uuid4().hex[:12]}")
    session_type: Mapped[str] = mapped_column(String(32), nullable=False)  # "researcher" | "student_guest"
    researcher_id: Mapped[str | None] = mapped_column(
        String(64),
        ForeignKey("researchers.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    guest_session_id: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    token_jti: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True, index=True)
    is_revoked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    researcher = relationship("Researcher", back_populates="sessions")
