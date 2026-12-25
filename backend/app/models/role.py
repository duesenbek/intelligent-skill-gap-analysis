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
    from app.models.analysis import AnalysisSession
    from app.models.diagnostic import DiagnosticQuestion
    from app.models.user import User


class RoleProfile(Base):
    __tablename__ = "role_profiles"
    __table_args__ = (
        UniqueConstraint("slug", "version", name="uq_role_profiles_slug_version"),
        CheckConstraint("slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'", name="chk_role_profiles_slug"),
        CheckConstraint("version >= 1", name="chk_role_profiles_version"),
        CheckConstraint(
            "seniority IN ('intern', 'junior', 'middle', 'senior')",
            name="chk_role_profiles_seniority",
        ),
        CheckConstraint(
            "status IN ('draft', 'published', 'archived')",
            name="chk_role_profiles_status",
        ),
        CheckConstraint(
            "(status = 'published' AND published_at IS NOT NULL) OR (status <> 'published')",
            name="chk_role_profiles_published_at",
        ),
        Index("idx_role_profiles_slug_status_ver", "slug", "status", text("version DESC")),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    slug: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    seniority: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'draft'"))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    author: Mapped["User | None"] = relationship(
        back_populates="authored_profiles", foreign_keys=[created_by]
    )
    requirements: Mapped[list["RoleRequirement"]] = relationship(
        back_populates="role_profile", cascade="all, delete-orphan"
    )
    analysis_sessions: Mapped[list["AnalysisSession"]] = relationship(
        back_populates="role_profile"
    )


class Skill(Base):
    __tablename__ = "skills"
    __table_args__ = (
        CheckConstraint("slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'", name="chk_skills_slug"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    slug: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    role_requirements: Mapped[list["RoleRequirement"]] = relationship(back_populates="skill")
    learning_resources: Mapped[list["LearningResource"]] = relationship(
        back_populates="skill", cascade="all, delete-orphan"
    )
    diagnostic_questions: Mapped[list["DiagnosticQuestion"]] = relationship(
        back_populates="skill", cascade="all, delete-orphan"
    )
    prerequisites: Mapped[list["SkillPrerequisite"]] = relationship(
        back_populates="skill",
        foreign_keys="SkillPrerequisite.skill_id",
        cascade="all, delete-orphan",
    )
    dependent_links: Mapped[list["SkillPrerequisite"]] = relationship(
        back_populates="prerequisite_skill",
        foreign_keys="SkillPrerequisite.prerequisite_skill_id",
        cascade="all, delete-orphan",
    )


class RoleRequirement(Base):
    __tablename__ = "role_requirements"
    __table_args__ = (
        UniqueConstraint("role_profile_id", "skill_id", name="uq_role_requirements_profile_skill"),
        CheckConstraint("required_level BETWEEN 1 AND 5", name="chk_role_req_level"),
        CheckConstraint(
            "importance_weight > 0 AND importance_weight <= 1.000",
            name="chk_role_req_weight",
        ),
        CheckConstraint("vacancy_sample_size > 0", name="chk_role_req_vacancy_sample"),
        CheckConstraint(
            "vacancy_hit_count >= 0 AND vacancy_hit_count <= vacancy_sample_size",
            name="chk_role_req_vacancy_hits",
        ),
        CheckConstraint("estimated_hours_per_level > 0", name="chk_role_req_hours_per_level"),
        Index("idx_role_requirements_profile", "role_profile_id"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    role_profile_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("role_profiles.id", ondelete="CASCADE"),
        nullable=False,
    )
    skill_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="RESTRICT"),
        nullable=False,
    )
    required_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    importance_weight: Mapped[Decimal] = mapped_column(Numeric(4, 3), nullable=False)
    vacancy_sample_size: Mapped[int] = mapped_column(Integer, nullable=False)
    vacancy_hit_count: Mapped[int] = mapped_column(Integer, nullable=False)
    estimated_hours_per_level: Mapped[Decimal] = mapped_column(Numeric(5, 1), nullable=False)

    role_profile: Mapped["RoleProfile"] = relationship(back_populates="requirements")
    skill: Mapped["Skill"] = relationship(back_populates="role_requirements")


class SkillPrerequisite(Base):
    __tablename__ = "skill_prerequisites"
    __table_args__ = (
        CheckConstraint("skill_id <> prerequisite_skill_id", name="chk_skill_prereq_no_self_loop"),
        Index("idx_skill_prerequisites_prereq", "prerequisite_skill_id"),
    )

    skill_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="CASCADE"),
        primary_key=True,
    )
    prerequisite_skill_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="CASCADE"),
        primary_key=True,
    )

    skill: Mapped["Skill"] = relationship(
        back_populates="prerequisites", foreign_keys=[skill_id]
    )
    prerequisite_skill: Mapped["Skill"] = relationship(
        back_populates="dependent_links", foreign_keys=[prerequisite_skill_id]
    )


class LearningResource(Base):
    __tablename__ = "learning_resources"
    __table_args__ = (
        CheckConstraint("url ~ '^https?://'", name="chk_learning_res_url"),
        CheckConstraint(
            "resource_type IN ('documentation', 'course', 'book', 'article', 'project', 'video')",
            name="chk_learning_res_type",
        ),
        CheckConstraint(
            "target_min_level BETWEEN 1 AND 5 AND target_max_level BETWEEN 1 AND 5 AND target_max_level >= target_min_level",
            name="chk_learning_res_levels",
        ),
        CheckConstraint(
            "estimated_hours IS NULL OR estimated_hours > 0",
            name="chk_learning_res_hours",
        ),
        Index(
            "idx_learning_resources_skill_levels",
            "skill_id",
            "target_min_level",
            "target_max_level",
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
    title: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    resource_type: Mapped[str] = mapped_column(Text, nullable=False)
    target_min_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    target_max_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    estimated_hours: Mapped[Decimal | None] = mapped_column(Numeric(5, 1), nullable=True)
    is_free: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    skill: Mapped["Skill"] = relationship(back_populates="learning_resources")
