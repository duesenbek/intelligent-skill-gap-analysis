"""Initial CareerLens schema (11 tables, constraints, indexes, triggers)

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-25 00:00:00.000000+00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")

    # 1. users
    op.create_table(
        "users",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("email", sa.Text(), nullable=False, unique=True),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("full_name", sa.Text(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False, server_default=sa.text("'student'")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint("email = lower(email)", name="chk_users_email_lowercase"),
        sa.CheckConstraint("role IN ('student', 'admin')", name="chk_users_role"),
    )

    # 2. role_profiles
    op.create_table(
        "role_profiles",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("slug", sa.Text(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("seniority", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False, server_default=sa.text("'draft'")),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("slug", "version", name="uq_role_profiles_slug_version"),
        sa.CheckConstraint("slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'", name="chk_role_profiles_slug"),
        sa.CheckConstraint("version >= 1", name="chk_role_profiles_version"),
        sa.CheckConstraint(
            "seniority IN ('intern', 'junior', 'middle', 'senior')",
            name="chk_role_profiles_seniority",
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'published', 'archived')",
            name="chk_role_profiles_status",
        ),
        sa.CheckConstraint(
            "(status = 'published' AND published_at IS NOT NULL) OR (status <> 'published')",
            name="chk_role_profiles_published_at",
        ),
    )

    # 3. skills
    op.create_table(
        "skills",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("slug", sa.Text(), nullable=False, unique=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("category", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint("slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'", name="chk_skills_slug"),
    )

    # 4. role_requirements
    op.create_table(
        "role_requirements",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "role_profile_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("role_profiles.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "skill_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("skills.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("required_level", sa.SmallInteger(), nullable=False),
        sa.Column("importance_weight", sa.Numeric(4, 3), nullable=False),
        sa.Column("vacancy_sample_size", sa.Integer(), nullable=False),
        sa.Column("vacancy_hit_count", sa.Integer(), nullable=False),
        sa.Column("estimated_hours_per_level", sa.Numeric(5, 1), nullable=False),
        sa.UniqueConstraint(
            "role_profile_id", "skill_id", name="uq_role_requirements_profile_skill"
        ),
        sa.CheckConstraint("required_level BETWEEN 1 AND 5", name="chk_role_req_level"),
        sa.CheckConstraint(
            "importance_weight > 0 AND importance_weight <= 1.000",
            name="chk_role_req_weight",
        ),
        sa.CheckConstraint("vacancy_sample_size > 0", name="chk_role_req_vacancy_sample"),
        sa.CheckConstraint(
            "vacancy_hit_count >= 0 AND vacancy_hit_count <= vacancy_sample_size",
            name="chk_role_req_vacancy_hits",
        ),
        sa.CheckConstraint("estimated_hours_per_level > 0", name="chk_role_req_hours_per_level"),
    )

    # 5. skill_prerequisites
    op.create_table(
        "skill_prerequisites",
        sa.Column(
            "skill_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("skills.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "prerequisite_skill_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("skills.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.CheckConstraint(
            "skill_id <> prerequisite_skill_id", name="chk_skill_prereq_no_self_loop"
        ),
    )

    # 6. learning_resources
    op.create_table(
        "learning_resources",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "skill_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("skills.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("resource_type", sa.Text(), nullable=False),
        sa.Column("target_min_level", sa.SmallInteger(), nullable=False),
        sa.Column("target_max_level", sa.SmallInteger(), nullable=False),
        sa.Column("estimated_hours", sa.Numeric(5, 1), nullable=True),
        sa.Column("is_free", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint("url ~ '^https?://'", name="chk_learning_res_url"),
        sa.CheckConstraint(
            "resource_type IN ('documentation', 'course', 'book', 'article', 'project', 'video')",
            name="chk_learning_res_type",
        ),
        sa.CheckConstraint(
            "target_min_level BETWEEN 1 AND 5 AND target_max_level BETWEEN 1 AND 5 AND target_max_level >= target_min_level",
            name="chk_learning_res_levels",
        ),
        sa.CheckConstraint(
            "estimated_hours IS NULL OR estimated_hours > 0", name="chk_learning_res_hours"
        ),
    )

    # 7. analysis_sessions
    op.create_table(
        "analysis_sessions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "role_profile_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("role_profiles.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "scoring_method",
            sa.Text(),
            nullable=False,
            server_default=sa.text("'weighted_gap_v1'"),
        ),
        sa.Column("hours_per_week", sa.Numeric(4, 1), nullable=True),
        sa.Column("readiness_score", sa.Numeric(5, 2), nullable=False),
        sa.Column(
            "total_estimated_hours",
            sa.Numeric(6, 1),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint(
            "scoring_method IN ('weighted_gap_v1', 'unweighted_gap_v1', 'evidence_adjusted_v1')",
            name="chk_sessions_scoring_method",
        ),
        sa.CheckConstraint(
            "hours_per_week IS NULL OR (hours_per_week >= 1.0 AND hours_per_week <= 80.0)",
            name="chk_sessions_hours_per_week",
        ),
        sa.CheckConstraint(
            "readiness_score BETWEEN 0.00 AND 100.00", name="chk_sessions_readiness"
        ),
        sa.CheckConstraint("total_estimated_hours >= 0", name="chk_sessions_total_hours"),
    )

    # 8. session_ratings
    op.create_table(
        "session_ratings",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "session_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("analysis_sessions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "skill_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("skills.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("current_level", sa.SmallInteger(), nullable=True),
        sa.Column("is_unknown", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("evidence_url", sa.Text(), nullable=True),
        sa.Column(
            "evidence_type",
            sa.Text(),
            nullable=False,
            server_default=sa.text("'self_reported'"),
        ),
        sa.UniqueConstraint("session_id", "skill_id", name="uq_session_ratings_session_skill"),
        sa.CheckConstraint(
            "(is_unknown = TRUE AND current_level IS NULL) OR (is_unknown = FALSE AND current_level BETWEEN 1 AND 5)",
            name="chk_session_ratings_unknown_vs_level",
        ),
        sa.CheckConstraint(
            "evidence_type IN ('self_reported', 'evidence_linked', 'quiz_checked')",
            name="chk_session_ratings_evidence_type",
        ),
        sa.CheckConstraint(
            "evidence_url IS NULL OR evidence_url ~ '^https?://'",
            name="chk_session_ratings_evidence_url_fmt",
        ),
        sa.CheckConstraint(
            "evidence_type <> 'evidence_linked' OR evidence_url IS NOT NULL",
            name="chk_session_ratings_evidence_url_req",
        ),
    )

    # 9. gap_results
    op.create_table(
        "gap_results",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "session_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("analysis_sessions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "skill_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("skills.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("required_level", sa.SmallInteger(), nullable=False),
        sa.Column("effective_current_level", sa.SmallInteger(), nullable=False),
        sa.Column("gap_value", sa.SmallInteger(), nullable=False),
        sa.Column("priority_score", sa.Numeric(6, 3), nullable=False),
        sa.Column("roadmap_order", sa.Integer(), nullable=False),
        sa.Column(
            "estimated_hours",
            sa.Numeric(6, 1),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column("scheduled_week", sa.Integer(), nullable=True),
        sa.Column(
            "calibration_flag", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.UniqueConstraint("session_id", "skill_id", name="uq_gap_results_session_skill"),
        sa.UniqueConstraint("session_id", "roadmap_order", name="uq_gap_results_session_order"),
        sa.CheckConstraint("required_level BETWEEN 1 AND 5", name="chk_gap_results_required"),
        sa.CheckConstraint(
            "effective_current_level BETWEEN 0 AND 5", name="chk_gap_results_effective"
        ),
        sa.CheckConstraint("gap_value BETWEEN 0 AND 5", name="chk_gap_results_gap"),
        sa.CheckConstraint("priority_score >= 0", name="chk_gap_results_priority"),
        sa.CheckConstraint("roadmap_order >= 1", name="chk_gap_results_order"),
        sa.CheckConstraint("estimated_hours >= 0", name="chk_gap_results_hours"),
        sa.CheckConstraint(
            "scheduled_week IS NULL OR scheduled_week >= 1",
            name="chk_gap_results_scheduled_week",
        ),
        sa.CheckConstraint(
            "gap_value > 0 OR scheduled_week IS NULL",
            name="chk_gap_results_zero_gap_schedule",
        ),
    )

    # 10. diagnostic_questions
    op.create_table(
        "diagnostic_questions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "skill_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("skills.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("target_level", sa.SmallInteger(), nullable=False),
        sa.Column("prompt", sa.Text(), nullable=False),
        sa.Column("options", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("correct_option_index", sa.SmallInteger(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint("target_level BETWEEN 1 AND 5", name="chk_diag_q_target_level"),
        sa.CheckConstraint(
            "jsonb_typeof(options) = 'array' AND jsonb_array_length(options) BETWEEN 2 AND 6",
            name="chk_diag_q_options_array",
        ),
        sa.CheckConstraint(
            "correct_option_index >= 0 AND correct_option_index < jsonb_array_length(options)",
            name="chk_diag_q_correct_idx",
        ),
    )

    # 11. quiz_attempts
    op.create_table(
        "quiz_attempts",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "session_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("analysis_sessions.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "skill_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("skills.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("questions_asked", sa.SmallInteger(), nullable=False),
        sa.Column("correct_answers", sa.SmallInteger(), nullable=False),
        sa.Column("verified_level", sa.SmallInteger(), nullable=False),
        sa.Column("answers_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "completed_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint("questions_asked BETWEEN 3 AND 5", name="chk_quiz_questions_asked"),
        sa.CheckConstraint(
            "correct_answers >= 0 AND correct_answers <= questions_asked",
            name="chk_quiz_correct_answers",
        ),
        sa.CheckConstraint("verified_level BETWEEN 1 AND 5", name="chk_quiz_verified_level"),
        sa.CheckConstraint(
            "jsonb_typeof(answers_payload) = 'array'", name="chk_quiz_answers_array"
        ),
    )

    # Indexes (Section 8)
    op.create_index(
        "idx_role_profiles_slug_status_ver",
        "role_profiles",
        ["slug", "status", sa.text("version DESC")],
    )
    op.create_index("idx_role_requirements_profile", "role_requirements", ["role_profile_id"])
    op.create_index(
        "idx_skill_prerequisites_prereq", "skill_prerequisites", ["prerequisite_skill_id"]
    )
    op.create_index(
        "idx_learning_resources_skill_levels",
        "learning_resources",
        ["skill_id", "target_min_level", "target_max_level"],
    )
    op.create_index(
        "idx_analysis_sessions_user_created",
        "analysis_sessions",
        ["user_id", sa.text("created_at DESC")],
    )
    op.create_index("idx_analysis_sessions_profile", "analysis_sessions", ["role_profile_id"])
    op.create_index("idx_session_ratings_session", "session_ratings", ["session_id"])
    op.create_index(
        "idx_gap_results_session_order", "gap_results", ["session_id", "roadmap_order"]
    )
    op.create_index(
        "idx_diagnostic_questions_skill_active",
        "diagnostic_questions",
        ["skill_id", "target_level"],
        postgresql_where=sa.text("is_active = TRUE"),
    )
    op.create_index(
        "idx_quiz_attempts_user_skill_time",
        "quiz_attempts",
        ["user_id", "skill_id", sa.text("completed_at DESC")],
    )

    # Triggers (Section 6)
    op.execute(
        """
        CREATE OR REPLACE FUNCTION enforce_role_profile_immutability()
        RETURNS TRIGGER AS $$
        BEGIN
            IF TG_OP = 'DELETE' THEN
                IF OLD.status IN ('published', 'archived') THEN
                    RAISE EXCEPTION 'Cannot delete % role_profile %', OLD.status, OLD.id;
                END IF;
                RETURN OLD;
            END IF;

            IF OLD.status = 'published' THEN
                IF NEW.status = 'archived'
                   AND NEW.slug = OLD.slug
                   AND NEW.version = OLD.version
                   AND NEW.title = OLD.title
                   AND NEW.description = OLD.description
                   AND NEW.seniority = OLD.seniority
                   AND NEW.published_at = OLD.published_at THEN
                    RETURN NEW;
                END IF;
                RAISE EXCEPTION 'Published role_profile % is immutable; create a new version instead', OLD.id;
            END IF;

            IF OLD.status = 'archived' THEN
                RAISE EXCEPTION 'Archived role_profile % is immutable', OLD.id;
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;

        CREATE TRIGGER trg_role_profiles_immutable
        BEFORE UPDATE OR DELETE ON role_profiles
        FOR EACH ROW EXECUTE FUNCTION enforce_role_profile_immutability();
        """
    )

    op.execute(
        """
        CREATE OR REPLACE FUNCTION enforce_role_requirements_immutability()
        RETURNS TRIGGER AS $$
        DECLARE
            v_status TEXT;
            v_profile_id UUID;
        BEGIN
            v_profile_id := COALESCE(NEW.role_profile_id, OLD.role_profile_id);
            SELECT status INTO v_status FROM role_profiles WHERE id = v_profile_id;

            IF v_status IN ('published', 'archived') THEN
                RAISE EXCEPTION 'Cannot modify role_requirements for % role_profile %', v_status, v_profile_id;
            END IF;

            RETURN COALESCE(NEW, OLD);
        END;
        $$ LANGUAGE plpgsql;

        CREATE TRIGGER trg_role_requirements_immutable
        BEFORE INSERT OR UPDATE OR DELETE ON role_requirements
        FOR EACH ROW EXECUTE FUNCTION enforce_role_requirements_immutability();
        """
    )

    op.execute(
        """
        CREATE OR REPLACE FUNCTION enforce_skill_prerequisites_acyclic()
        RETURNS TRIGGER AS $$
        BEGIN
            IF EXISTS (
                WITH RECURSIVE ancestors(id) AS (
                    SELECT prerequisite_skill_id
                    FROM skill_prerequisites
                    WHERE skill_id = NEW.prerequisite_skill_id
                    UNION
                    SELECT sp.prerequisite_skill_id
                    FROM skill_prerequisites sp
                    JOIN ancestors a ON sp.skill_id = a.id
                )
                SELECT 1 FROM ancestors WHERE id = NEW.skill_id
            ) THEN
                RAISE EXCEPTION 'Cycle detected in skill_prerequisites for (% -> %)',
                    NEW.skill_id, NEW.prerequisite_skill_id;
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;

        CREATE TRIGGER trg_skill_prerequisites_acyclic
        BEFORE INSERT OR UPDATE ON skill_prerequisites
        FOR EACH ROW EXECUTE FUNCTION enforce_skill_prerequisites_acyclic();
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_skill_prerequisites_acyclic ON skill_prerequisites;")
    op.execute("DROP FUNCTION IF EXISTS enforce_skill_prerequisites_acyclic();")
    op.execute("DROP TRIGGER IF EXISTS trg_role_requirements_immutable ON role_requirements;")
    op.execute("DROP FUNCTION IF EXISTS enforce_role_requirements_immutability();")
    op.execute("DROP TRIGGER IF EXISTS trg_role_profiles_immutable ON role_profiles;")
    op.execute("DROP FUNCTION IF EXISTS enforce_role_profile_immutability();")

    op.drop_index("idx_quiz_attempts_user_skill_time", table_name="quiz_attempts")
    op.drop_index("idx_diagnostic_questions_skill_active", table_name="diagnostic_questions")
    op.drop_index("idx_gap_results_session_order", table_name="gap_results")
    op.drop_index("idx_session_ratings_session", table_name="session_ratings")
    op.drop_index("idx_analysis_sessions_profile", table_name="analysis_sessions")
    op.drop_index("idx_analysis_sessions_user_created", table_name="analysis_sessions")
    op.drop_index("idx_learning_resources_skill_levels", table_name="learning_resources")
    op.drop_index("idx_skill_prerequisites_prereq", table_name="skill_prerequisites")
    op.drop_index("idx_role_requirements_profile", table_name="role_requirements")
    op.drop_index("idx_role_profiles_slug_status_ver", table_name="role_profiles")

    op.drop_table("quiz_attempts")
    op.drop_table("diagnostic_questions")
    op.drop_table("gap_results")
    op.drop_table("session_ratings")
    op.drop_table("analysis_sessions")
    op.drop_table("learning_resources")
    op.drop_table("skill_prerequisites")
    op.drop_table("role_requirements")
    op.drop_table("skills")
    op.drop_table("role_profiles")
    op.drop_table("users")
