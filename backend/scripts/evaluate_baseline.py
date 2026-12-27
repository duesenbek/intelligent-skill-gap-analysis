"""Generate synthetic benchmark fixture and run TC-03/TC-04/TC-08 evaluation."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.engine import (  # noqa: E402
    SkillRatingInput,
    benchmark_latency,
    compute_gap_analysis,
    evaluate_profiles,
    load_taxonomy,
)


def build_synthetic_fixture(bundle) -> dict:
    """Create 12 deterministic synthetic test profiles covering key edge cases.

    Note: Expected labels are derived from the documented deterministic baseline
    rules strictly for regression/verification testing (TC-03/TC-04). They are
    NOT independent human-expert labels (planned for Weeks 7-9).
    """
    raw_specs = [
        ("SYN-01", "junior-backend-developer", "All skills satisfied (zero gaps)", {
            "python-fundamentals": (4, False, "quiz_checked", 4),
            "sql-postgresql": (3, False, "evidence_linked", None),
            "fastapi-rest-apis": (3, False, "quiz_checked", 3),
            "automated-testing-pytest": (3, False, "self_reported", None),
            "docker-basics": (2, False, "self_reported", None),
            "git-workflow": (3, False, "evidence_linked", None),
        }),
        ("SYN-02", "junior-backend-developer", "All skills unknown (treated as 0)", {
            "python-fundamentals": (None, True, "self_reported", None),
            "sql-postgresql": (None, True, "self_reported", None),
            "fastapi-rest-apis": (None, True, "self_reported", None),
            "automated-testing-pytest": (None, True, "self_reported", None),
            "docker-basics": (None, True, "self_reported", None),
            "git-workflow": (None, True, "self_reported", None),
        }),
        ("SYN-03", "junior-backend-developer", "All skills self-rated level 1 (distinct from unknown)", {
            "python-fundamentals": (1, False, "self_reported", None),
            "sql-postgresql": (1, False, "self_reported", None),
            "fastapi-rest-apis": (1, False, "self_reported", None),
            "automated-testing-pytest": (1, False, "self_reported", None),
            "docker-basics": (1, False, "self_reported", None),
            "git-workflow": (1, False, "self_reported", None),
        }),
        ("SYN-04", "junior-backend-developer", "Mixed student profile with unknown FastAPI & Docker", {
            "python-fundamentals": (3, False, "quiz_checked", 2),
            "sql-postgresql": (2, False, "self_reported", None),
            "fastapi-rest-apis": (None, True, "self_reported", None),
            "automated-testing-pytest": (1, False, "self_reported", None),
            "docker-basics": (None, True, "self_reported", None),
            "git-workflow": (3, False, "evidence_linked", None),
        }),
        ("SYN-05", "junior-backend-developer", "Overconfident self-rater vs quiz verification", {
            "python-fundamentals": (5, False, "quiz_checked", 3),
            "sql-postgresql": (4, False, "quiz_checked", 2),
            "fastapi-rest-apis": (4, False, "quiz_checked", 2),
            "automated-testing-pytest": (3, False, "quiz_checked", 1),
            "docker-basics": (2, False, "self_reported", None),
            "git-workflow": (4, False, "quiz_checked", 4),
        }),
        ("SYN-06", "junior-backend-developer", "Underconfident graduate profile", {
            "python-fundamentals": (2, False, "quiz_checked", 4),
            "sql-postgresql": (1, False, "quiz_checked", 3),
            "fastapi-rest-apis": (2, False, "quiz_checked", 3),
            "automated-testing-pytest": (2, False, "self_reported", None),
            "docker-basics": (1, False, "evidence_linked", None),
            "git-workflow": (2, False, "quiz_checked", 3),
        }),
        ("SYN-07", "junior-flutter-developer", "All skills satisfied (zero gaps)", {
            "dart-fundamentals": (4, False, "quiz_checked", 4),
            "async-dart-streams": (3, False, "self_reported", None),
            "flutter-widgets-layout": (4, False, "evidence_linked", None),
            "flutter-state-management": (3, False, "quiz_checked", 3),
            "flutter-rest-networking": (3, False, "self_reported", None),
            "git-workflow": (3, False, "self_reported", None),
        }),
        ("SYN-08", "junior-flutter-developer", "All skills unknown", {
            "dart-fundamentals": (None, True, "self_reported", None),
            "async-dart-streams": (None, True, "self_reported", None),
            "flutter-widgets-layout": (None, True, "self_reported", None),
            "flutter-state-management": (None, True, "self_reported", None),
            "flutter-rest-networking": (None, True, "self_reported", None),
            "git-workflow": (None, True, "self_reported", None),
        }),
        ("SYN-09", "junior-flutter-developer", "Student transitioning from web", {
            "dart-fundamentals": (2, False, "self_reported", None),
            "async-dart-streams": (1, False, "self_reported", None),
            "flutter-widgets-layout": (2, False, "self_reported", None),
            "flutter-state-management": (None, True, "self_reported", None),
            "flutter-rest-networking": (2, False, "evidence_linked", None),
            "git-workflow": (3, False, "evidence_linked", None),
        }),
        ("SYN-10", "junior-flutter-developer", "Tie-breaking equal gap values across Dart/Flutter", {
            "dart-fundamentals": (2, False, "self_reported", None),
            "async-dart-streams": (1, False, "self_reported", None),
            "flutter-widgets-layout": (2, False, "self_reported", None),
            "flutter-state-management": (1, False, "self_reported", None),
            "flutter-rest-networking": (1, False, "self_reported", None),
            "git-workflow": (1, False, "self_reported", None),
        }),
        ("SYN-11", "junior-flutter-developer", "Graduate with strong UI but weak async/state", {
            "dart-fundamentals": (3, False, "quiz_checked", 3),
            "async-dart-streams": (1, False, "quiz_checked", 2),
            "flutter-widgets-layout": (4, False, "evidence_linked", None),
            "flutter-state-management": (1, False, "self_reported", None),
            "flutter-rest-networking": (2, False, "self_reported", None),
            "git-workflow": (4, False, "evidence_linked", None),
        }),
        ("SYN-12", "junior-flutter-developer", "Exceeds benchmark levels", {
            "dart-fundamentals": (5, False, "quiz_checked", 5),
            "async-dart-streams": (5, False, "self_reported", None),
            "flutter-widgets-layout": (5, False, "evidence_linked", None),
            "flutter-state-management": (4, False, "self_reported", None),
            "flutter-rest-networking": (4, False, "self_reported", None),
            "git-workflow": (5, False, "evidence_linked", None),
        }),
    ]

    cases = []
    for pid, role_slug, description, rating_spec in raw_specs:
        role = bundle.role_profiles[role_slug]
        ratings_objs = []
        ratings_json = []
        for skill_slug, (level, is_unknown, ev_type, verified) in rating_spec.items():
            url = "https://github.com/example/portfolio" if ev_type == "evidence_linked" else None
            ratings_objs.append(
                SkillRatingInput(
                    skill_slug=skill_slug,
                    current_level=level,
                    is_unknown=is_unknown,
                    evidence_type=ev_type,
                    evidence_url=url,
                    verified_level=verified,
                )
            )
            entry = {
                "skill_slug": skill_slug,
                "current_level": level,
                "is_unknown": is_unknown,
                "evidence_type": ev_type,
            }
            if url:
                entry["evidence_url"] = url
            if verified is not None:
                entry["verified_level"] = verified
            ratings_json.append(entry)

        orders = {}
        expected_gaps = {}
        for method in ("unweighted_gap_v1", "weighted_gap_v1", "evidence_adjusted_v1"):
            res = compute_gap_analysis(role, bundle.skills, ratings_objs, method, 10.0)
            orders[method] = [i.skill_slug for i in res.gaps_by_priority]
            if method == "weighted_gap_v1":
                expected_gaps = {i.skill_slug: i.gap_value for i in res.roadmap}

        cases.append(
            {
                "id": pid,
                "role_slug": role_slug,
                "description": description,
                "hours_per_week": 10.0,
                "ratings": ratings_json,
                "expected_gaps": expected_gaps,
                "expected_priority_order_by_method": orders,
            }
        )

    return {
        "schema_version": "1.0",
        "data_status": "synthetic_benchmark_only",
        "disclaimer": "Deterministic synthetic fixtures for automated regression testing (TC-03/TC-04). Independent human-expert reference labels are scheduled for Weeks 7-9.",
        "cases": cases,
    }


def main() -> None:
    data_dir = BACKEND_DIR / "data"
    bundle = load_taxonomy(data_dir / "role_profiles_v1.json")

    fixture_path = data_dir / "eval_profiles_synthetic.json"
    if "--regenerate-fixture" in sys.argv or not fixture_path.exists():
        fixture = build_synthetic_fixture(bundle)
        fixture_path.write_text(json.dumps(fixture, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote synthetic fixture: {fixture_path} ({len(fixture['cases'])} cases)")
    else:
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

    eval_summaries = {}
    for method in ("unweighted_gap_v1", "weighted_gap_v1", "evidence_adjusted_v1"):
        summary = evaluate_profiles(bundle, fixture["cases"], method)
        eval_summaries[method] = {
            k: v for k, v in asdict(summary).items() if k != "per_profile"
        }

    latency_rows = [
        benchmark_latency(skill_count=6, iterations=200, concurrency=1),
        benchmark_latency(skill_count=25, iterations=200, concurrency=1),
        benchmark_latency(skill_count=100, iterations=100, concurrency=1),
        benchmark_latency(skill_count=500, iterations=30, concurrency=1),
        benchmark_latency(skill_count=25, iterations=200, concurrency=20),
    ]

    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "data_status": "synthetic_benchmark_only",
        "python_version": sys.version.split()[0],
        "platform": sys.platform,
        "evaluation": eval_summaries,
        "latency_engine_only_ms": latency_rows,
    }
    out_path = data_dir / "eval_results_mtr.json"
    out_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
