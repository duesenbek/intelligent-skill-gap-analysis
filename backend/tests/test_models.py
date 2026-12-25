import re
from pathlib import Path

from sqlalchemy import CheckConstraint, UniqueConstraint

import app.models  # noqa: F401
from app.database import Base
from app.seed import (
    PLACEHOLDER_PREREQUISITES,
    PLACEHOLDER_QUESTIONS,
    PLACEHOLDER_RESOURCES,
    PLACEHOLDER_ROLE_PROFILES,
    PLACEHOLDER_SKILLS,
)

EXPECTED_TABLES = {
    "users",
    "role_profiles",
    "skills",
    "role_requirements",
    "skill_prerequisites",
    "learning_resources",
    "analysis_sessions",
    "session_ratings",
    "gap_results",
    "diagnostic_questions",
    "quiz_attempts",
}

EXPECTED_INDEXES = {
    "idx_role_profiles_slug_status_ver",
    "idx_role_requirements_profile",
    "idx_skill_prerequisites_prereq",
    "idx_learning_resources_skill_levels",
    "idx_analysis_sessions_user_created",
    "idx_analysis_sessions_profile",
    "idx_session_ratings_session",
    "idx_gap_results_session_order",
    "idx_diagnostic_questions_skill_active",
    "idx_quiz_attempts_user_skill_time",
}


def test_metadata_registers_all_eleven_tables() -> None:
    assert set(Base.metadata.tables.keys()) == EXPECTED_TABLES


def test_metadata_registers_all_specified_indexes() -> None:
    actual_indexes = {
        idx.name for table in Base.metadata.tables.values() for idx in table.indexes
    }
    assert EXPECTED_INDEXES.issubset(actual_indexes)


def test_key_constraints_match_schema_specification() -> None:
    def check_names(table_name: str) -> set[str]:
        table = Base.metadata.tables[table_name]
        return {c.name for c in table.constraints if isinstance(c, CheckConstraint) and c.name}

    def unique_names(table_name: str) -> set[str]:
        table = Base.metadata.tables[table_name]
        return {c.name for c in table.constraints if isinstance(c, UniqueConstraint) and c.name}

    assert {"chk_users_email_lowercase", "chk_users_role"} <= check_names("users")
    assert "uq_role_profiles_slug_version" in unique_names("role_profiles")
    assert {
        "chk_role_profiles_slug",
        "chk_role_profiles_version",
        "chk_role_profiles_seniority",
        "chk_role_profiles_status",
        "chk_role_profiles_published_at",
    } <= check_names("role_profiles")
    assert "uq_role_requirements_profile_skill" in unique_names("role_requirements")
    assert {
        "chk_role_req_level",
        "chk_role_req_weight",
        "chk_role_req_vacancy_sample",
        "chk_role_req_vacancy_hits",
        "chk_role_req_hours_per_level",
    } <= check_names("role_requirements")
    assert "chk_skill_prereq_no_self_loop" in check_names("skill_prerequisites")
    assert "uq_session_ratings_session_skill" in unique_names("session_ratings")
    assert {
        "chk_session_ratings_unknown_vs_level",
        "chk_session_ratings_evidence_type",
        "chk_session_ratings_evidence_url_fmt",
        "chk_session_ratings_evidence_url_req",
    } <= check_names("session_ratings")
    assert {"uq_gap_results_session_skill", "uq_gap_results_session_order"} <= unique_names(
        "gap_results"
    )
    assert {
        "chk_gap_results_scheduled_week",
        "chk_gap_results_zero_gap_schedule",
    } <= check_names("gap_results")
    assert {
        "chk_diag_q_target_level",
        "chk_diag_q_options_array",
        "chk_diag_q_correct_idx",
    } <= check_names("diagnostic_questions")
    assert {
        "chk_quiz_questions_asked",
        "chk_quiz_correct_answers",
        "chk_quiz_verified_level",
        "chk_quiz_answers_array",
    } <= check_names("quiz_attempts")


def test_seed_placeholder_data_respects_all_invariants() -> None:
    slug_re = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
    skill_slugs = {skill["slug"] for skill in PLACEHOLDER_SKILLS}
    assert len(skill_slugs) == len(PLACEHOLDER_SKILLS)
    for slug in skill_slugs:
        assert slug_re.match(slug)

    # Acyclic prerequisite graph check (Kahn's algorithm)
    adj: dict[str, list[str]] = {s: [] for s in skill_slugs}
    indegree: dict[str, int] = {s: 0 for s in skill_slugs}
    for skill_slug, prereq_slug in PLACEHOLDER_PREREQUISITES:
        assert skill_slug != prereq_slug
        assert skill_slug in skill_slugs and prereq_slug in skill_slugs
        adj[prereq_slug].append(skill_slug)
        indegree[skill_slug] += 1

    queue = [s for s, deg in indegree.items() if deg == 0]
    visited = 0
    while queue:
        node = queue.pop()
        visited += 1
        for nxt in adj[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    assert visited == len(skill_slugs)

    profile_keys = {(p["slug"], p["version"]) for p in PLACEHOLDER_ROLE_PROFILES}
    assert ("junior-backend-developer", 1) in profile_keys
    assert ("junior-flutter-developer", 1) in profile_keys
    for profile in PLACEHOLDER_ROLE_PROFILES:
        assert slug_re.match(profile["slug"])
        for req in profile["requirements"]:
            assert req["skill_slug"] in skill_slugs
            assert 1 <= req["required_level"] <= 5
            assert 0 < req["importance_weight"] <= 1
            assert req["vacancy_sample_size"] > 0
            assert 0 <= req["vacancy_hit_count"] <= req["vacancy_sample_size"]
            assert req["estimated_hours_per_level"] > 0

    for res in PLACEHOLDER_RESOURCES:
        assert res["skill_slug"] in skill_slugs
        assert res["url"].startswith(("http://", "https://"))
        assert 1 <= res["target_min_level"] <= res["target_max_level"] <= 5
        assert res["estimated_hours"] > 0

    for q in PLACEHOLDER_QUESTIONS:
        assert q["skill_slug"] in skill_slugs
        assert 1 <= q["target_level"] <= 5
        assert 2 <= len(q["options"]) <= 6
        assert 0 <= q["correct_option_index"] < len(q["options"])


def test_initial_alembic_migration_exists_with_triggers() -> None:
    migration_file = Path("alembic/versions/0001_initial_schema.py")
    source = migration_file.read_text(encoding="utf-8")
    assert 'revision: str = "0001_initial_schema"' in source
    assert "trg_role_profiles_immutable" in source
    assert "trg_role_requirements_immutable" in source
    assert "trg_skill_prerequisites_acyclic" in source
