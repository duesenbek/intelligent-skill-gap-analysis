from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.diagnostic import QuizAttempt
    from app.models.role import RoleProfile, Skill
    from app.models.user import User


class AnalysisSession(Base):
    __tablename__ = "analysis_sessions"
    __table_args__ = (
        CheckConstraint(
            "scoring_method IN ('weighted_gap_v1', 'unweighted_gap_v1', 'evidence_adjusted_v1')",
            name="chk_sessions_scoring_method",
        ),
        CheckConstraint(
            "hours_per_week IS NULL OR (hours_per_week >= 1.0 AND hours_per_week <= 80.0)",
            name="chk_sessions_hours_per_week",
        ),
        CheckConstraint(
            "readiness_score BETWEEN 0.00 AND 100.00",
            name="chk_sessions_readiness",
        ),
        CheckConstraint("total_estimated_hours >= 0", name="chk_sessions_total_hours"),
        Index("idx_analysis_sessions_user_created", "user_id", text("created_at DESC")),
        Index("idx_analysis_sessions_profile", "role_profile_id"),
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
    role_profile_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("role_profiles.id", ondelete="RESTRICT"),
        nullable=False,
    )
    scoring_method: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=text("'weighted_gap_v1'")
    )
    hours_per_week: Mapped[Decimal | None] = mapped_column(Numeric(4, 1), nullable=True)
    readiness_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    total_estimated_hours: Mapped[Decimal] = mapped_column(
        Numeric(6, 1), nullable=False, server_default=text("0")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="analysis_sessions")
    role_profile: Mapped["RoleProfile"] = relationship(back_populates="analysis_sessions")
    ratings: Mapped[list["SessionRating"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )
    gap_results: Mapped[list["GapResult"]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )
    quiz_attempts: Mapped[list["QuizAttempt"]] = relationship(back_populates="session")


class SessionRating(Base):
    __tablename__ = "session_ratings"
    __table_args__ = (
        UniqueConstraint("session_id", "skill_id", name="uq_session_ratings_session_skill"),
        CheckConstraint(
            "(is_unknown = TRUE AND current_level IS NULL) OR (is_unknown = FALSE AND current_level BETWEEN 1 AND 5)",
            name="chk_session_ratings_unknown_vs_level",
        ),
        CheckConstraint(
            "evidence_type IN ('self_reported', 'evidence_linked', 'quiz_checked')",
            name="chk_session_ratings_evidence_type",
        ),
        CheckConstraint(
            "evidence_url IS NULL OR evidence_url ~ '^https?://'",
            name="chk_session_ratings_evidence_url_fmt",
        ),
        CheckConstraint(
            "evidence_type <> 'evidence_linked' OR evidence_url IS NOT NULL",
            name="chk_session_ratings_evidence_url_req",
        ),
        Index("idx_session_ratings_session", "session_id"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    session_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("analysis_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    skill_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="RESTRICT"),
        nullable=False,
    )
    current_level: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    is_unknown: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    evidence_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_type: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=text("'self_reported'")
    )

    session: Mapped["AnalysisSession"] = relationship(back_populates="ratings")
    skill: Mapped["Skill"] = relationship()


class GapResult(Base):
    __tablename__ = "gap_results"
    __table_args__ = (
        UniqueConstraint("session_id", "skill_id", name="uq_gap_results_session_skill"),
        UniqueConstraint("session_id", "roadmap_order", name="uq_gap_results_session_order"),
        CheckConstraint("required_level BETWEEN 1 AND 5", name="chk_gap_results_required"),
        CheckConstraint(
            "effective_current_level BETWEEN 0 AND 5",
            name="chk_gap_results_effective",
        ),
        CheckConstraint("gap_value BETWEEN 0 AND 5", name="chk_gap_results_gap"),
        CheckConstraint("priority_score >= 0", name="chk_gap_results_priority"),
        CheckConstraint("roadmap_order >= 1", name="chk_gap_results_order"),
        CheckConstraint("estimated_hours >= 0", name="chk_gap_results_hours"),
        CheckConstraint(
            "scheduled_week IS NULL OR scheduled_week >= 1",
            name="chk_gap_results_scheduled_week",
        ),
        CheckConstraint(
            "gap_value > 0 OR scheduled_week IS NULL",
            name="chk_gap_results_zero_gap_schedule",
        ),
        Index("idx_gap_results_session_order", "session_id", "roadmap_order"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    session_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("analysis_sessions.id", ondelete="CASCADE"),
        nullable=False,
    )
    skill_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="RESTRICT"),
        nullable=False,
    )
    required_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    effective_current_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    gap_value: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    priority_score: Mapped[Decimal] = mapped_column(Numeric(6, 3), nullable=False)
    roadmap_order: Mapped[int] = mapped_column(Integer, nullable=False)
    estimated_hours: Mapped[Decimal] = mapped_column(
        Numeric(6, 1), nullable=False, server_default=text("0")
    )
    scheduled_week: Mapped[int | None] = mapped_column(Integer, nullable=True)
    calibration_flag: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false")
    )
    rationale: Mapped[str] = mapped_column(Text, nullable=False)

    session: Mapped["AnalysisSession"] = relationship(back_populates="gap_results")
    skill: Mapped["Skill"] = relationship()
