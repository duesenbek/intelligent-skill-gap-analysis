"""End-to-end CLI demo for Kuanysh Asaubayev's CareerLens analysis engine (MTR)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.engine import (  # noqa: E402
    CycleError,
    SkillNormalizer,
    SkillRatingInput,
    compute_gap_analysis,
    export_roadmap_markdown,
    load_taxonomy,
    prerequisite_violations,
)
from app.engine.loader import validate_dag  # noqa: E402


def main() -> None:
    bundle = load_taxonomy(BACKEND_DIR / "data" / "role_profiles_v1.json")
    print(f"[1] Loaded taxonomy: {len(bundle.skills)} skills, {len(bundle.role_profiles)} roles ({bundle.data_status})")

    normalizer = SkillNormalizer(bundle.skills)
    raw_inputs = ["Postgres", "FastAPI", "py", "riverpod", "unknown_tool_xyz"]
    print("\n[2] Skill normalization demo:")
    for raw in raw_inputs:
        m = normalizer.normalize(raw)
        print(f"    {raw!r:20s} -> {str(m.matched_slug):28s} ({m.method}, conf={m.confidence})")

    role = bundle.role_profiles["junior-backend-developer"]
    ratings = [
        SkillRatingInput("python-fundamentals", 3, evidence_type="quiz_checked", verified_level=2),
        SkillRatingInput("sql-postgresql", 2, evidence_type="self_reported"),
        SkillRatingInput("fastapi-rest-apis", None, is_unknown=True),
        SkillRatingInput("automated-testing-pytest", 1, evidence_type="self_reported"),
        SkillRatingInput("docker-basics", None, is_unknown=True),
        SkillRatingInput("git-workflow", 3, evidence_type="evidence_linked", evidence_url="https://github.com/duesenbek/intelligent-skill-gap-analysis"),
    ]

    print("\n[3] Scoring method comparison (Junior Backend Developer):")
    for method in ("unweighted_gap_v1", "weighted_gap_v1", "evidence_adjusted_v1"):
        res = compute_gap_analysis(role, bundle.skills, ratings, method, hours_per_week=10.0)
        top3 = ", ".join(f"{g.skill_slug}({g.priority_score:.2f})" for g in res.gaps_by_priority[:3])
        print(f"    {method:22s} | readiness={res.readiness_score:5.1f}% | hours={res.total_estimated_hours:4.1f}h | weeks={res.total_scheduled_weeks} | top3: {top3}")

    primary = compute_gap_analysis(role, bundle.skills, ratings, "weighted_gap_v1", hours_per_week=10.0)
    print(f"\n[4] Prerequisite violations: {prerequisite_violations(primary)} (expected 0)")

    print("\n[5] Cycle rejection check:")
    try:
        validate_dag({"a", "b", "c"}, [("a", "b"), ("b", "c"), ("c", "a")])
    except CycleError as exc:
        print(f"    Caught CycleError as expected: {exc}")

    print("\n[6] Sample API-aligned JSON item (top gap):")
    top = primary.gaps_by_priority[0]
    sample = {
        "skill_slug": top.skill_slug,
        "required_level": top.required_level,
        "current_level": top.current_level,
        "effective_current_level": top.effective_current_level,
        "is_unknown": top.is_unknown,
        "evidence_type": top.evidence_type,
        "gap_value": top.gap_value,
        "priority_score": top.priority_score,
        "roadmap_order": top.roadmap_order,
        "estimated_hours": top.estimated_hours,
        "scheduled_week": top.scheduled_week,
        "calibration_flag": top.calibration_flag,
        "rationale": top.rationale,
        "prerequisite_skill_slugs": list(top.prerequisite_slugs),
    }
    print(json.dumps(sample, indent=2))

    print("\n[7] Exported Markdown roadmap preview:")
    print("\n".join(export_roadmap_markdown(primary).splitlines()[:16]))


if __name__ == "__main__":
    main()
