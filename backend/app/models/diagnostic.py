from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    SmallInteger,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.analysis import AnalysisSession
    from app.models.role import Skill
    from app.models.user import User


class DiagnosticQuestion(Base):
    __tablename__ = "diagnostic_questions"
    __table_args__ = (
        CheckConstraint("target_level BETWEEN 1 AND 5", name="chk_diag_q_target_level"),
        CheckConstraint(
            "jsonb_typeof(options) = 'array' AND jsonb_array_length(options) BETWEEN 2 AND 6",
            name="chk_diag_q_options_array",
        ),
        CheckConstraint(
            "correct_option_index >= 0 AND correct_option_index < jsonb_array_length(options)",
            name="chk_diag_q_correct_idx",
        ),
        Index(
            "idx_diagnostic_questions_skill_active",
            "skill_id",
            "target_level",
            postgresql_where=text("is_active = TRUE"),
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    skill_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="CASCADE"),
        nullable=False,
    )
    target_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    options: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    correct_option_index: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    skill: Mapped["Skill"] = relationship(back_populates="diagnostic_questions")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    __table_args__ = (
        CheckConstraint("questions_asked BETWEEN 3 AND 5", name="chk_quiz_questions_asked"),
        CheckConstraint(
            "correct_answers >= 0 AND correct_answers <= questions_asked",
            name="chk_quiz_correct_answers",
        ),
        CheckConstraint("verified_level BETWEEN 1 AND 5", name="chk_quiz_verified_level"),
        CheckConstraint("jsonb_typeof(answers_payload) = 'array'", name="chk_quiz_answers_array"),
        Index(
            "idx_quiz_attempts_user_skill_time",
            "user_id",
            "skill_id",
            text("completed_at DESC"),
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    session_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("analysis_sessions.id", ondelete="SET NULL"),
        nullable=True,
    )
    skill_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="RESTRICT"),
        nullable=False,
    )
    questions_asked: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    correct_answers: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    verified_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    answers_payload: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False)
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="quiz_attempts")
    session: Mapped["AnalysisSession | None"] = relationship(back_populates="quiz_attempts")
    skill: Mapped["Skill"] = relationship()
