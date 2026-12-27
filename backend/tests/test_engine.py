"""Unit and algorithm tests for CareerLens skill-gap engine (TC-03, TC-04, TC-05)."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.engine import (
    CycleError,
    RoleProfile,
    RoleRequirement,
    SkillRatingInput,
    ValidationError,
    compare_analyses,
    compute_gap_analysis,
    export_roadmap_markdown,
    load_taxonomy,
    prerequisite_violations,
)
from app.engine.loader import validate_dag

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "role_profiles_v1.json"


@pytest.fixture(scope="module")
def bundle():
    return load_taxonomy(DATA_PATH)


def test_taxonomy_bundle_loads_and_matches_seed_roles(bundle) -> None:
    assert "junior-backend-developer" in bundle.role_profiles
    assert "junior-flutter-developer" in bundle.role_profiles
    assert len(bundle.skills) == 11
    assert len(bundle.prerequisites) == 8


def test_unknown_rating_strictly_distinct_from_level_one(bundle) -> None:
    role = bundle.role_profiles["junior-backend-developer"]
    ratings = [
        SkillRatingInput("python-fundamentals", current_level=3, is_unknown=False),
        SkillRatingInput("sql-postgresql", current_level=None, is_unknown=True),
        SkillRatingInput("fastapi-rest-apis", current_level=1, is_unknown=False),
        SkillRatingInput("automated-testing-pytest", current_level=1, is_unknown=False),
        SkillRatingInput("docker-basics", current_level=None, is_unknown=True),
        SkillRatingInput("git-workflow", current_level=3, is_unknown=False),
    ]
    result = compute_gap_analysis(role, bundle.skills, ratings, "weighted_gap_v1", 10.0)
    by_slug = {i.skill_slug: i for i in result.roadmap}

    assert by_slug["sql-postgresql"].is_unknown is True
    assert by_slug["sql-postgresql"].current_level is None
    assert by_slug["sql-postgresql"].effective_current_level == 0
    assert by_slug["sql-postgresql"].gap_value == 3
    assert by_slug["sql-postgresql"].calibration_flag == "unknown"

    assert by_slug["fastapi-rest-apis"].is_unknown is False
    assert by_slug["fastapi-rest-apis"].current_level == 1
    assert by_slug["fastapi-rest-apis"].effective_current_level == 1
    assert by_slug["fastapi-rest-apis"].gap_value == 2
    assert by_slug["fastapi-rest-apis"].calibration_flag == "unverified_self_report"


def test_three_scoring_methods_produce_expected_formulas(bundle) -> None:
    role = bundle.role_profiles["junior-backend-developer"]
    ratings = [
        SkillRatingInput("python-fundamentals", 2, evidence_type="quiz_checked", verified_level=2),
        SkillRatingInput("sql-postgresql", 1, evidence_type="evidence_linked", evidence_url="https://github.com/example/repo"),
        SkillRatingInput("fastapi-rest-apis", None, is_unknown=True),
        SkillRatingInput("automated-testing-pytest", 3, evidence_type="self_reported"),
        SkillRatingInput("docker-basics", 2, evidence_type="self_reported"),
        SkillRatingInput("git-workflow", 3, evidence_type="self_reported"),
    ]
    unw = {i.skill_slug: i for i in compute_gap_analysis(role, bundle.skills, ratings, "unweighted_gap_v1", 10).gaps_by_priority}
    wgt = {i.skill_slug: i for i in compute_gap_analysis(role, bundle.skills, ratings, "weighted_gap_v1", 10).gaps_by_priority}
    evd = {i.skill_slug: i for i in compute_gap_analysis(role, bundle.skills, ratings, "evidence_adjusted_v1", 10).gaps_by_priority}

    # python-fundamentals: req=4, curr=2 -> gap=2, weight=0.95, quiz_checked=0.95
    assert unw["python-fundamentals"].priority_score == 2.0
    assert wgt["python-fundamentals"].priority_score == 1.9
    assert evd["python-fundamentals"].priority_score == round(2 * 0.95 * 0.95, 3)

    # fastapi-rest-apis: req=3, unknown -> gap=3, weight=0.92, unknown=1.15
    assert unw["fastapi-rest-apis"].priority_score == 3.0
    assert wgt["fastapi-rest-apis"].priority_score == 2.76
    assert evd["fastapi-rest-apis"].priority_score == round(3 * 0.92 * 1.15, 3)

    # sql-postgresql: evidence_linked -> factor 1.00 (same as weighted)
    assert evd["sql-postgresql"].priority_score == wgt["sql-postgresql"].priority_score


def test_topological_roadmap_respects_all_prerequisites(bundle) -> None:
    role = bundle.role_profiles["junior-flutter-developer"]
    ratings = [
        SkillRatingInput("dart-fundamentals", 1),
        SkillRatingInput("async-dart-streams", 1),
        SkillRatingInput("flutter-widgets-layout", 1),
        SkillRatingInput("flutter-state-management", None, is_unknown=True),
        SkillRatingInput("flutter-rest-networking", None, is_unknown=True),
        SkillRatingInput("git-workflow", 3),
    ]
    result = compute_gap_analysis(role, bundle.skills, ratings, "weighted_gap_v1", 12.0)
    assert prerequisite_violations(result) == 0

    pos = {i.skill_slug: i.roadmap_order for i in result.roadmap}
    assert pos["dart-fundamentals"] < pos["async-dart-streams"]
    assert pos["dart-fundamentals"] < pos["flutter-widgets-layout"]
    assert pos["flutter-widgets-layout"] < pos["flutter-state-management"]
    assert pos["async-dart-streams"] < pos["flutter-rest-networking"]


def test_zero_gap_skill_has_null_scheduled_week_and_no_resources(bundle) -> None:
    role = bundle.role_profiles["junior-backend-developer"]
    ratings = [
        SkillRatingInput(req.skill_slug, req.required_level) for req in role.requirements
    ]
    result = compute_gap_analysis(role, bundle.skills, ratings, "weighted_gap_v1", 10.0)
    assert result.readiness_score == 100.0
    assert result.total_estimated_hours == 0.0
    assert result.total_scheduled_weeks == 0
    for item in result.roadmap:
        assert item.gap_value == 0
        assert item.scheduled_week is None
        assert item.resources == ()
        assert item.severity == "satisfied"


def test_cycle_and_self_loop_rejected() -> None:
    with pytest.raises(CycleError, match="Self-loop"):
        validate_dag({"a", "b"}, [("a", "a")])
    with pytest.raises(CycleError, match="Cycle detected"):
        validate_dag({"a", "b", "c"}, [("a", "b"), ("b", "c"), ("c", "a")])


def test_calibration_flags_detect_bias(bundle) -> None:
    role = bundle.role_profiles["junior-backend-developer"]
    ratings = [
        SkillRatingInput("python-fundamentals", 4, evidence_type="quiz_checked", verified_level=2),
        SkillRatingInput("sql-postgresql", 1, evidence_type="quiz_checked", verified_level=3),
        SkillRatingInput("fastapi-rest-apis", 3, evidence_type="quiz_checked", verified_level=3),
        SkillRatingInput("automated-testing-pytest", 2, evidence_type="self_reported"),
        SkillRatingInput("docker-basics", 2, evidence_type="evidence_linked", evidence_url="https://github.com/org/app"),
        SkillRatingInput("git-workflow", None, is_unknown=True),
    ]
    result = compute_gap_analysis(role, bundle.skills, ratings)
    flags = {i.skill_slug: i.calibration_flag for i in result.roadmap}
    assert flags["python-fundamentals"] == "overestimated"
    assert flags["sql-postgresql"] == "underestimated"
    assert flags["fastapi-rest-apis"] == "aligned"
    assert flags["automated-testing-pytest"] == "unverified_self_report"
    assert flags["docker-basics"] == "not_applicable"
    assert flags["git-workflow"] == "unknown"


@pytest.mark.parametrize(
    "bad_rating,match",
    [
        (SkillRatingInput("python-fundamentals", 0), "current_level"),
        (SkillRatingInput("python-fundamentals", 6), "current_level"),
        (SkillRatingInput("python-fundamentals", 2, is_unknown=True), "must be None"),
        (SkillRatingInput("python-fundamentals", None, is_unknown=False), "current_level"),
        (SkillRatingInput("python-fundamentals", 2, evidence_type="evidence_linked"), "evidence_url"),
        (SkillRatingInput("unknown-skill", 2), "not required"),
    ],
)
def test_invalid_ratings_rejected(bundle, bad_rating, match) -> None:
    role = bundle.role_profiles["junior-backend-developer"]
    with pytest.raises(ValidationError, match=match):
        compute_gap_analysis(role, bundle.skills, [bad_rating])


def test_duplicate_ratings_and_bad_budget_rejected(bundle) -> None:
    role = bundle.role_profiles["junior-backend-developer"]
    dup = [
        SkillRatingInput("python-fundamentals", 2),
        SkillRatingInput("python-fundamentals", 3),
    ]
    with pytest.raises(ValidationError, match="Duplicate"):
        compute_gap_analysis(role, bundle.skills, dup)
    with pytest.raises(ValidationError, match="hours_per_week"):
        compute_gap_analysis(role, bundle.skills, [], hours_per_week=0.5)
    with pytest.raises(ValidationError, match="scoring_method"):
        compute_gap_analysis(role, bundle.skills, [], scoring_method="invalid")  # type: ignore[arg-type]


def test_cyclic_role_profile_rejected(bundle) -> None:
    cyclic_role = RoleProfile(
        slug="cyclic-role",
        version=1,
        title="Cyclic Role",
        description="Invalid role with cycle",
        seniority="junior",
        status="draft",
        requirements=(
            RoleRequirement("python-fundamentals", 3, 0.8, 10, 5, 5.0, ("sql-postgresql",)),
            RoleRequirement("sql-postgresql", 3, 0.8, 10, 5, 5.0, ("python-fundamentals",)),
        ),
    )
    with pytest.raises(CycleError):
        compute_gap_analysis(cyclic_role, bundle.skills, [])


def test_compare_analyses_and_markdown_export(bundle) -> None:
    role = bundle.role_profiles["junior-backend-developer"]
    before = compute_gap_analysis(
        role,
        bundle.skills,
        [SkillRatingInput("python-fundamentals", 2), SkillRatingInput("sql-postgresql", 1)],
        hours_per_week=10.0,
    )
    after = compute_gap_analysis(
        role,
        bundle.skills,
        [SkillRatingInput("python-fundamentals", 4), SkillRatingInput("sql-postgresql", 3)],
        hours_per_week=10.0,
    )
    diff = compare_analyses(before, after)
    assert diff["readiness_delta"] > 0
    assert diff["hours_delta"] < 0

    md = export_roadmap_markdown(before)
    assert "# CareerLens Study Roadmap — Junior Backend Developer (v1)" in md
    assert "## Week 1" in md
    assert "- [ ] **1." in md
    assert "Rationale:" in md
