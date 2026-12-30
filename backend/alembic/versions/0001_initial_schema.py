"""Initial ScholaLens database schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-30
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "researchers",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("institution_name", sa.String(length=200), nullable=False),
        sa.Column("department", sa.String(length=150), nullable=False),
        sa.Column("research_area", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False, server_default="researcher"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_researchers_email", "researchers", ["email"], unique=True)

    op.create_table(
        "user_sessions",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("session_type", sa.String(length=32), nullable=False),
        sa.Column(
            "researcher_id",
            sa.String(length=64),
            sa.ForeignKey("researchers.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("guest_session_id", sa.String(length=128), nullable=True),
        sa.Column("token_jti", sa.String(length=64), nullable=True),
        sa.Column("is_revoked", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_user_sessions_researcher_id", "user_sessions", ["researcher_id"])
    op.create_index("ix_user_sessions_guest_session_id", "user_sessions", ["guest_session_id"])
    op.create_index("ix_user_sessions_token_jti", "user_sessions", ["token_jti"], unique=True)

    op.create_table(
        "documents",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column(
            "owner_researcher_id",
            sa.String(length=64),
            sa.ForeignKey("researchers.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("guest_session_id", sa.String(length=128), nullable=True),
        sa.Column("mode", sa.String(length=32), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("stored_filename", sa.String(length=255), nullable=False, unique=True),
        sa.Column("storage_path", sa.String(length=500), nullable=False),
        sa.Column("mime_type", sa.String(length=128), nullable=False),
        sa.Column("file_type", sa.String(length=16), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("page_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="processing"),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("authors", sa.String(length=500), nullable=True),
        sa.Column("year", sa.Integer(), nullable=True),
        sa.Column("venue", sa.String(length=255), nullable=True),
        sa.Column("methodology", sa.Text(), nullable=True),
        sa.Column("findings", sa.Text(), nullable=True),
        sa.Column("limitations", sa.Text(), nullable=True),
        sa.Column("uploaded_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_documents_owner_researcher_id", "documents", ["owner_researcher_id"])
    op.create_index("ix_documents_guest_session_id", "documents", ["guest_session_id"])
    op.create_index("ix_documents_mode", "documents", ["mode"])

    op.create_table(
        "chat_sessions",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("mode", sa.String(length=32), nullable=False),
        sa.Column(
            "owner_researcher_id",
            sa.String(length=64),
            sa.ForeignKey("researchers.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("guest_session_id", sa.String(length=128), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_chat_sessions_owner_researcher_id", "chat_sessions", ["owner_researcher_id"])
    op.create_index("ix_chat_sessions_guest_session_id", "chat_sessions", ["guest_session_id"])
    op.create_index("ix_chat_sessions_mode", "chat_sessions", ["mode"])

    op.create_table(
        "chat_messages",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column(
            "session_id",
            sa.String(length=64),
            sa.ForeignKey("chat_sessions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("citations", sa.JSON(), nullable=True),
        sa.Column("is_mock", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_chat_messages_session_id", "chat_messages", ["session_id"])

    op.create_table(
        "quizzes",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("difficulty", sa.String(length=32), nullable=False),
        sa.Column("document_ids", sa.JSON(), nullable=False),
        sa.Column(
            "owner_researcher_id",
            sa.String(length=64),
            sa.ForeignKey("researchers.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("guest_session_id", sa.String(length=128), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_quizzes_owner_researcher_id", "quizzes", ["owner_researcher_id"])
    op.create_index("ix_quizzes_guest_session_id", "quizzes", ["guest_session_id"])

    op.create_table(
        "quiz_questions",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column(
            "quiz_id",
            sa.String(length=64),
            sa.ForeignKey("quizzes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("topic", sa.String(length=150), nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("options", sa.JSON(), nullable=False),
        sa.Column("correct_option_id", sa.String(length=16), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_index("ix_quiz_questions_quiz_id", "quiz_questions", ["quiz_id"])

    op.create_table(
        "quiz_results",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column(
            "quiz_id",
            sa.String(length=64),
            sa.ForeignKey("quizzes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "owner_researcher_id",
            sa.String(length=64),
            sa.ForeignKey("researchers.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("guest_session_id", sa.String(length=128), nullable=True),
        sa.Column("answers", sa.JSON(), nullable=False),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("total", sa.Integer(), nullable=False),
        sa.Column("percentage", sa.Integer(), nullable=False),
        sa.Column("weak_topics", sa.JSON(), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_quiz_results_quiz_id", "quiz_results", ["quiz_id"])
    op.create_index("ix_quiz_results_owner_researcher_id", "quiz_results", ["owner_researcher_id"])
    op.create_index("ix_quiz_results_guest_session_id", "quiz_results", ["guest_session_id"])


def downgrade() -> None:
    op.drop_table("quiz_results")
    op.drop_table("quiz_questions")
    op.drop_table("quizzes")
    op.drop_table("chat_messages")
    op.drop_table("chat_sessions")
    op.drop_table("documents")
    op.drop_table("user_sessions")
    op.drop_table("researchers")
