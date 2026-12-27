"""Tests for evaluation metrics and latency benchmark helper (TC-03, TC-04, TC-08)."""

from __future__ import annotations

import json
from pathlib import Path

from app.engine import (
    benchmark_latency,
    evaluate_profiles,
    kendall_tau_b,
    load_taxonomy,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def test_kendall_tau_b_bounds_and_exact_cases() -> None:
    a = ["s1", "s2", "s3", "s4"]
    assert kendall_tau_b(a, a) == 1.0
    assert kendall_tau_b(a, list(reversed(a))) == -1.0
    assert kendall_tau_b(a, ["s1", "s3", "s2", "s4"]) == round((5 - 1) / 6, 4)


def test_evaluate_profiles_on_synthetic_fixture() -> None:
    bundle = load_taxonomy(DATA_DIR / "role_profiles_v1.json")
    cases = json.loads((DATA_DIR / "eval_profiles_synthetic.json").read_text(encoding="utf-8"))["cases"]

    for method in ("unweighted_gap_v1", "weighted_gap_v1", "evidence_adjusted_v1"):
        summary = evaluate_profiles(bundle, cases, method)  # type: ignore[arg-type]
        assert summary.profile_count == len(cases)
        assert summary.overall_gap_agreement == 1.0
        assert summary.mean_kendall_tau == 1.0
        assert summary.total_prereq_violations == 0
        assert summary.data_status == "synthetic_benchmark_only"


def test_latency_benchmark_under_sla() -> None:
    stats = benchmark_latency(skill_count=25, iterations=40, concurrency=4)
    assert stats["p95_ms"] < 2500.0  # NFR-01 SLA ceiling (engine-only, excludes network/DB)
    assert stats["median_ms"] <= stats["p95_ms"] <= stats["max_ms"]
