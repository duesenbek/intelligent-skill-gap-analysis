"""Evaluation metrics and latency benchmark harness for CareerLens (TC-03, TC-04, TC-08)."""

from __future__ import annotations

import math
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any

from app.engine.analyzer import compute_gap_analysis
from app.engine.types import (
    AnalysisResult,
    RoleProfile,
    RoleRequirement,
    ScoringMethod,
    SkillDefinition,
    SkillRatingInput,
    TaxonomyBundle,
)


def kendall_tau_b(expected_order: list[str], actual_order: list[str]) -> float:
    """Compute Kendall's tau-b rank correlation between two permutations."""
    if len(expected_order) != len(actual_order):
        raise ValueError("Rankings must have equal length.")
    n = len(expected_order)
    if n < 2:
        return 1.0
    rank_expected = {slug: idx for idx, slug in enumerate(expected_order)}
    rank_actual = {slug: idx for idx, slug in enumerate(actual_order)}
    if set(rank_expected) != set(rank_actual):
        raise ValueError("Rankings must contain identical items.")

    concordant = 0
    discordant = 0
    items = list(expected_order)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = items[i], items[j]
            diff_e = rank_expected[a] - rank_expected[b]
            diff_a = rank_actual[a] - rank_actual[b]
            if diff_e * diff_a > 0:
                concordant += 1
            elif diff_e * diff_a < 0:
                discordant += 1
    denom = n * (n - 1) / 2
    return round((concordant - discordant) / denom, 4)


def prerequisite_violations(result: AnalysisResult) -> int:
    """Count prerequisite edges violated by roadmap order (target: 0)."""
    position = {item.skill_slug: item.roadmap_order for item in result.roadmap}
    violations = 0
    for item in result.roadmap:
        for prereq in item.prerequisite_slugs:
            if prereq in position and position[prereq] >= item.roadmap_order:
                violations += 1
    return violations


@dataclass(frozen=True)
class ProfileEvalOutcome:
    profile_id: str
    role_slug: str
    exact_gap_matches: int
    total_skills: int
    gap_agreement: float
    priority_kendall_tau: float
    prereq_violations: int
    mean_self_report_bias: float | None


@dataclass(frozen=True)
class BenchmarkSummary:
    scoring_method: ScoringMethod
    data_status: str
    profile_count: int
    total_skill_checks: int
    overall_gap_agreement: float
    mean_kendall_tau: float
    total_prereq_violations: int
    mean_self_report_bias: float | None
    overestimation_count: int
    underestimation_count: int
    per_profile: tuple[ProfileEvalOutcome, ...]


def evaluate_profiles(
    bundle: TaxonomyBundle,
    cases: list[dict[str, Any]],
    scoring_method: ScoringMethod = "weighted_gap_v1",
) -> BenchmarkSummary:
    """Evaluate engine output against synthetic/reference expected labels."""
    outcomes: list[ProfileEvalOutcome] = []
    total_matches = 0
    total_checks = 0
    total_violations = 0
    all_biases: list[float] = []
    over_count = 0
    under_count = 0

    for case in cases:
        role = bundle.role_profiles[case["role_slug"]]
        ratings = [
            SkillRatingInput(
                skill_slug=r["skill_slug"],
                current_level=r.get("current_level"),
                is_unknown=bool(r.get("is_unknown", False)),
                evidence_type=r.get("evidence_type", "self_reported"),
                evidence_url=r.get("evidence_url"),
                verified_level=r.get("verified_level"),
            )
            for r in case["ratings"]
        ]
        result = compute_gap_analysis(
            role=role,
            skills=bundle.skills,
            ratings=ratings,
            scoring_method=scoring_method,
            hours_per_week=case.get("hours_per_week", 10.0),
        )

        expected_gaps: dict[str, int] = case["expected_gaps"]
        actual_gaps = {i.skill_slug: i.gap_value for i in result.roadmap}
        matches = sum(
            1 for slug, exp in expected_gaps.items() if actual_gaps.get(slug) == exp
        )
        n_skills = len(expected_gaps)
        total_matches += matches
        total_checks += n_skills

        expected_order: list[str] = case["expected_priority_order_by_method"][scoring_method]
        actual_order = [i.skill_slug for i in result.gaps_by_priority]
        tau = kendall_tau_b(expected_order, actual_order)
        violations = prerequisite_violations(result)
        total_violations += violations

        biases: list[float] = []
        for r in ratings:
            if not r.is_unknown and r.current_level is not None and r.verified_level is not None:
                diff = float(r.current_level - r.verified_level)
                biases.append(diff)
                all_biases.append(diff)
                if diff > 0:
                    over_count += 1
                elif diff < 0:
                    under_count += 1

        outcomes.append(
            ProfileEvalOutcome(
                profile_id=case["id"],
                role_slug=case["role_slug"],
                exact_gap_matches=matches,
                total_skills=n_skills,
                gap_agreement=round(matches / n_skills, 4) if n_skills else 1.0,
                priority_kendall_tau=tau,
                prereq_violations=violations,
                mean_self_report_bias=round(statistics.mean(biases), 3) if biases else None,
            )
        )

    return BenchmarkSummary(
        scoring_method=scoring_method,
        data_status="synthetic_benchmark_only",
        profile_count=len(outcomes),
        total_skill_checks=total_checks,
        overall_gap_agreement=round(total_matches / total_checks, 4) if total_checks else 1.0,
        mean_kendall_tau=round(
            statistics.mean(o.priority_kendall_tau for o in outcomes), 4
        )
        if outcomes
        else 1.0,
        total_prereq_violations=total_violations,
        mean_self_report_bias=round(statistics.mean(all_biases), 3) if all_biases else None,
        overestimation_count=over_count,
        underestimation_count=under_count,
        per_profile=tuple(outcomes),
    )


def _make_synthetic_role(skill_count: int) -> tuple[RoleProfile, dict[str, SkillDefinition], list[SkillRatingInput]]:
    skills: dict[str, SkillDefinition] = {}
    reqs: list[RoleRequirement] = []
    ratings: list[SkillRatingInput] = []
    for i in range(skill_count):
        slug = f"skill-{i:04d}"
        skills[slug] = SkillDefinition(
            slug=slug,
            name=f"Synthetic Skill {i}",
            category="Benchmark",
            description="Generated strictly for latency benchmarking.",
        )
        prereqs = (f"skill-{i - 1:04d}",) if i > 0 and i % 4 != 0 else ()
        reqs.append(
            RoleRequirement(
                skill_slug=slug,
                required_level=(i % 4) + 2,
                importance_weight=round(0.5 + (i % 5) * 0.1, 2),
                vacancy_sample_size=50,
                vacancy_hit_count=25 + (i % 25),
                estimated_hours_per_level=6.0,
                prerequisite_slugs=prereqs,
            )
        )
        if i % 7 == 0:
            ratings.append(SkillRatingInput(skill_slug=slug, current_level=None, is_unknown=True))
        else:
            ratings.append(SkillRatingInput(skill_slug=slug, current_level=(i % 5) + 1, is_unknown=False))

    role = RoleProfile(
        slug="synthetic-benchmark-role",
        version=1,
        title="Synthetic Benchmark Role",
        description="Latency test fixture",
        seniority="junior",
        status="draft",
        requirements=tuple(reqs),
    )
    return role, skills, ratings


def _percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    idx = max(0, min(len(ordered) - 1, math.ceil(pct * len(ordered)) - 1))
    return ordered[idx]


def benchmark_latency(
    skill_count: int,
    iterations: int = 100,
    concurrency: int = 1,
) -> dict[str, float | int]:
    """Measure pure engine latency (excluding network/DB) in milliseconds."""
    role, skills, ratings = _make_synthetic_role(skill_count)

    # Warm-up
    compute_gap_analysis(role, skills, ratings, "weighted_gap_v1", 10.0)

    def _run_once(_: int) -> float:
        start = time.perf_counter()
        compute_gap_analysis(role, skills, ratings, "weighted_gap_v1", 10.0)
        return (time.perf_counter() - start) * 1000.0

    if concurrency <= 1:
        samples = [_run_once(i) for i in range(iterations)]
    else:
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            samples = list(pool.map(_run_once, range(iterations)))

    return {
        "skill_count": skill_count,
        "iterations": iterations,
        "concurrency": concurrency,
        "median_ms": round(statistics.median(samples), 3),
        "p95_ms": round(_percentile(samples, 0.95), 3),
        "max_ms": round(max(samples), 3),
    }
