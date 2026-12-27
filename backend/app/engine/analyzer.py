"""Deterministic skill-gap calculation, priority ranking, and DAG roadmap planner."""

from __future__ import annotations

import heapq
import math
from typing import Iterable

from app.engine.loader import validate_dag, validate_role_profile
from app.engine.types import (
    AnalysisResult,
    CalibrationFlag,
    EvidenceType,
    GapResultItem,
    GapSeverity,
    RoleProfile,
    ScoringMethod,
    SkillDefinition,
    SkillRatingInput,
    ValidationError,
)

ALLOWED_SCORING_METHODS: set[str] = {
    "weighted_gap_v1",
    "unweighted_gap_v1",
    "evidence_adjusted_v1",
}
ALLOWED_EVIDENCE_TYPES: set[str] = {
    "self_reported",
    "evidence_linked",
    "quiz_checked",
}


def evidence_multiplier(evidence_type: EvidenceType, is_unknown: bool) -> float:
    """Return uncertainty factor aligned with src/domain/analysisEngine.ts."""
    if is_unknown:
        return 1.15
    if evidence_type == "self_reported":
        return 1.10
    if evidence_type == "evidence_linked":
        return 1.00
    if evidence_type == "quiz_checked":
        return 0.95
    raise ValidationError(f"Unsupported evidence_type: {evidence_type!r}")


def determine_calibration_flag(rating: SkillRatingInput | None) -> CalibrationFlag:
    """Classify alignment between self-reported and quiz-verified proficiency."""
    if rating is None or rating.is_unknown:
        return "unknown"
    if rating.verified_level is not None and rating.current_level is not None:
        diff = rating.current_level - rating.verified_level
        if diff >= 1:
            return "overestimated"
        if diff <= -1:
            return "underestimated"
        return "aligned"
    if rating.evidence_type == "self_reported":
        return "unverified_self_report"
    if rating.evidence_type == "evidence_linked":
        return "not_applicable"
    return "aligned"


def _validate_ratings(
    role: RoleProfile,
    ratings: Iterable[SkillRatingInput],
) -> dict[str, SkillRatingInput]:
    allowed_skills = {req.skill_slug for req in role.requirements}
    by_slug: dict[str, SkillRatingInput] = {}

    for rating in ratings:
        if rating.skill_slug not in allowed_skills:
            raise ValidationError(
                f"Skill {rating.skill_slug!r} is not required by role {role.slug!r}."
            )
        if rating.skill_slug in by_slug:
            raise ValidationError(f"Duplicate rating for skill {rating.skill_slug!r}.")
        if rating.evidence_type not in ALLOWED_EVIDENCE_TYPES:
            raise ValidationError(f"Invalid evidence_type: {rating.evidence_type!r}")

        if rating.is_unknown:
            if rating.current_level is not None:
                raise ValidationError(
                    f"Skill {rating.skill_slug!r}: when is_unknown=True, current_level must be None."
                )
        else:
            if rating.current_level is None or not (1 <= rating.current_level <= 5):
                raise ValidationError(
                    f"Skill {rating.skill_slug!r}: current_level must be an integer 1..5."
                )

        if rating.evidence_type == "evidence_linked":
            if not rating.evidence_url or not rating.evidence_url.startswith(
                ("http://", "https://")
            ):
                raise ValidationError(
                    f"Skill {rating.skill_slug!r}: evidence_linked requires an HTTP(S) evidence_url."
                )

        if rating.verified_level is not None and not (1 <= rating.verified_level <= 5):
            raise ValidationError(
                f"Skill {rating.skill_slug!r}: verified_level must be in 1..5."
            )

        by_slug[rating.skill_slug] = rating

    return by_slug


def _build_rationale(
    required_level: int,
    importance_weight: float,
    vacancy_hit_count: int,
    vacancy_sample_size: int,
    gap_value: int,
    priority_score: float,
    scoring_method: ScoringMethod,
    is_unknown: bool,
    evidence_type: EvidenceType,
    calibration_flag: CalibrationFlag,
) -> str:
    if gap_value == 0:
        return f"Meets benchmark level {required_level}/5."

    coverage_pct = round((vacancy_hit_count / vacancy_sample_size) * 100)
    unknown_note = " (unassessed; treated as level 0)" if is_unknown else ""
    cal_note = (
        f" Note: {calibration_flag.replace('_', ' ')}."
        if calibration_flag in {"overestimated", "underestimated", "unverified_self_report"}
        else ""
    )

    if scoring_method == "unweighted_gap_v1":
        return (
            f"Gap {gap_value}{unknown_note} = priority {priority_score:.2f} (unweighted). "
            f"Appears in {vacancy_hit_count}/{vacancy_sample_size} sample entries "
            f"({coverage_pct}%).{cal_note}"
        )
    if scoring_method == "evidence_adjusted_v1":
        mult = evidence_multiplier(evidence_type, is_unknown)
        return (
            f"Gap {gap_value}{unknown_note} x weight {importance_weight:.2f} "
            f"x evidence factor {mult:.2f} = priority {priority_score:.2f}. "
            f"Appears in {vacancy_hit_count}/{vacancy_sample_size} sample entries "
            f"({coverage_pct}%).{cal_note}"
        )
    return (
        f"Gap {gap_value}{unknown_note} x weight {importance_weight:.2f} "
        f"= priority {priority_score:.2f}. "
        f"Appears in {vacancy_hit_count}/{vacancy_sample_size} sample entries "
        f"({coverage_pct}%).{cal_note}"
    )


def topological_priority_order(
    role: RoleProfile,
    priority_by_slug: dict[str, float],
    gap_by_slug: dict[str, int],
) -> list[str]:
    """Kahn's DAG topological sort with max-priority heap tie-breaking.

    Guarantees every prerequisite precedes dependent skills while preferring
    higher-priority, larger-gap skills whenever multiple nodes are unlocked.
    """
    nodes = {req.skill_slug for req in role.requirements}
    edges = [
        (req.skill_slug, prereq)
        for req in role.requirements
        for prereq in req.prerequisite_slugs
        if prereq in nodes
    ]
    # Fail fast with a clear CycleError if graph is cyclic
    validate_dag(nodes, edges)

    adj: dict[str, list[str]] = {n: [] for n in nodes}
    indegree: dict[str, int] = {n: 0 for n in nodes}
    seen_edges: set[tuple[str, str]] = set()
    for skill_slug, prereq_slug in edges:
        if (skill_slug, prereq_slug) in seen_edges:
            continue
        seen_edges.add((skill_slug, prereq_slug))
        adj[prereq_slug].append(skill_slug)
        indegree[skill_slug] += 1

    # Min-heap keyed by (-priority_score, -gap_value, slug) for deterministic ordering
    heap: list[tuple[float, int, str]] = []
    for node in nodes:
        if indegree[node] == 0:
            heapq.heappush(heap, (-priority_by_slug[node], -gap_by_slug[node], node))

    ordered: list[str] = []
    while heap:
        _, _, current = heapq.heappop(heap)
        ordered.append(current)
        for nxt in adj[current]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(heap, (-priority_by_slug[nxt], -gap_by_slug[nxt], nxt))

    return ordered


def compute_gap_analysis(
    role: RoleProfile,
    skills: dict[str, SkillDefinition],
    ratings: Iterable[SkillRatingInput],
    scoring_method: ScoringMethod = "weighted_gap_v1",
    hours_per_week: float | None = 10.0,
) -> AnalysisResult:
    """Compute skill gaps, priorities, DAG roadmap order, and study schedule."""
    if scoring_method not in ALLOWED_SCORING_METHODS:
        raise ValidationError(f"Unsupported scoring_method: {scoring_method!r}")
    if hours_per_week is not None and not (1.0 <= hours_per_week <= 80.0):
        raise ValidationError(
            f"hours_per_week must be between 1.0 and 80.0 or None, got {hours_per_week}"
        )

    validate_role_profile(role, skills)
    ratings_map = _validate_ratings(role, ratings)

    total_required = 0
    total_achieved = 0
    raw_items: dict[str, GapResultItem] = {}
    priority_map: dict[str, float] = {}
    gap_map: dict[str, int] = {}

    for req in role.requirements:
        skill = skills[req.skill_slug]
        rating = ratings_map.get(req.skill_slug)
        is_unknown = rating is None or rating.is_unknown
        current_level = None if is_unknown else rating.current_level
        effective_current_level = 0 if is_unknown else (current_level or 0)
        evidence_type: EvidenceType = (
            rating.evidence_type if rating is not None else "self_reported"
        )
        calibration_flag = determine_calibration_flag(rating)

        total_required += req.required_level
        total_achieved += min(effective_current_level, req.required_level)

        gap_value = max(0, req.required_level - effective_current_level)
        if scoring_method == "unweighted_gap_v1":
            raw_priority = float(gap_value)
        elif scoring_method == "evidence_adjusted_v1":
            raw_priority = (
                gap_value
                * req.importance_weight
                * evidence_multiplier(evidence_type, is_unknown)
            )
        else:
            raw_priority = gap_value * req.importance_weight

        priority_score = round(raw_priority, 3)
        severity: GapSeverity = (
            "critical" if gap_value >= 2 else "moderate" if gap_value == 1 else "satisfied"
        )
        estimated_hours = round(gap_value * req.estimated_hours_per_level, 1)

        rationale = _build_rationale(
            required_level=req.required_level,
            importance_weight=req.importance_weight,
            vacancy_hit_count=req.vacancy_hit_count,
            vacancy_sample_size=req.vacancy_sample_size,
            gap_value=gap_value,
            priority_score=priority_score,
            scoring_method=scoring_method,
            is_unknown=is_unknown,
            evidence_type=evidence_type,
            calibration_flag=calibration_flag,
        )

        # Keep only resources overlapping target band up to required_level
        matched_resources = tuple(
            res
            for res in skill.resources
            if gap_value > 0
            and res.target_max_level >= max(1, effective_current_level)
            and res.target_min_level <= req.required_level
        )

        priority_map[req.skill_slug] = priority_score
        gap_map[req.skill_slug] = gap_value

        raw_items[req.skill_slug] = GapResultItem(
            skill_slug=req.skill_slug,
            skill_name=skill.name,
            category=skill.category,
            required_level=req.required_level,
            current_level=current_level,
            effective_current_level=effective_current_level,
            is_unknown=is_unknown,
            evidence_type=evidence_type,
            importance_weight=req.importance_weight,
            gap_value=gap_value,
            priority_score=priority_score,
            severity=severity,
            roadmap_order=0,
            estimated_hours=estimated_hours,
            scheduled_week=None,
            calibration_flag=calibration_flag,
            rationale=rationale,
            prerequisite_slugs=req.prerequisite_slugs,
            resources=matched_resources,
        )

    ordered_slugs = topological_priority_order(role, priority_map, gap_map)

    roadmap_items: list[GapResultItem] = []
    cumulative_hours = 0.0
    max_week = 0

    for idx, slug in enumerate(ordered_slugs, start=1):
        item = raw_items[slug]
        scheduled_week: int | None = None
        if item.gap_value > 0 and hours_per_week is not None:
            cumulative_hours += item.estimated_hours
            scheduled_week = max(1, math.ceil(cumulative_hours / hours_per_week))
            max_week = max(max_week, scheduled_week)
        roadmap_items.append(
            GapResultItem(
                **{
                    **item.__dict__,
                    "roadmap_order": idx,
                    "scheduled_week": scheduled_week,
                }
            )
        )

    gaps_by_priority = tuple(
        sorted(
            roadmap_items,
            key=lambda g: (-g.priority_score, -g.gap_value, g.skill_slug),
        )
    )

    readiness_score = (
        round((total_achieved / total_required) * 100.0, 1) if total_required > 0 else 0.0
    )
    total_estimated_hours = round(sum(i.estimated_hours for i in roadmap_items), 1)
    critical_count = sum(1 for i in roadmap_items if i.severity == "critical")
    moderate_count = sum(1 for i in roadmap_items if i.severity == "moderate")
    satisfied_count = sum(1 for i in roadmap_items if i.severity == "satisfied")

    return AnalysisResult(
        role_slug=role.slug,
        role_title=role.title,
        role_version=role.version,
        scoring_method=scoring_method,
        hours_per_week=hours_per_week,
        readiness_score=readiness_score,
        critical_gap_count=critical_count,
        moderate_gap_count=moderate_count,
        satisfied_count=satisfied_count,
        total_estimated_hours=total_estimated_hours,
        total_scheduled_weeks=max_week,
        gaps_by_priority=gaps_by_priority,
        roadmap=tuple(roadmap_items),
    )


def compare_analyses(before: AnalysisResult, after: AnalysisResult) -> dict[str, object]:
    """Compute longitudinal delta between two analysis runs on the same role."""
    if before.role_slug != after.role_slug:
        raise ValidationError("Cannot compare analyses from different target roles.")

    before_map = {item.skill_slug: item for item in before.roadmap}
    after_map = {item.skill_slug: item for item in after.roadmap}
    deltas = []
    for slug in sorted(set(before_map) & set(after_map)):
        b = before_map[slug]
        a = after_map[slug]
        deltas.append(
            {
                "skill_slug": slug,
                "gap_before": b.gap_value,
                "gap_after": a.gap_value,
                "gap_delta": a.gap_value - b.gap_value,
                "priority_before": b.priority_score,
                "priority_after": a.priority_score,
                "priority_delta": round(a.priority_score - b.priority_score, 3),
            }
        )

    return {
        "role_slug": before.role_slug,
        "readiness_delta": round(after.readiness_score - before.readiness_score, 1),
        "hours_delta": round(after.total_estimated_hours - before.total_estimated_hours, 1),
        "skills": deltas,
    }


def export_roadmap_markdown(result: AnalysisResult) -> str:
    """Export the ordered study roadmap as a Markdown checklist."""
    lines: list[str] = [
        f"# CareerLens Study Roadmap — {result.role_title} (v{result.role_version})",
        "",
        f"- **Scoring method:** `{result.scoring_method}`",
        f"- **Readiness score:** {result.readiness_score:.1f}%",
        f"- **Total estimated study hours:** {result.total_estimated_hours:.1f} h",
    ]
    if result.hours_per_week is not None:
        lines.append(
            f"- **Weekly budget:** {result.hours_per_week:.1f} h/week "
            f"({result.total_scheduled_weeks} week(s))"
        )
    lines.append("")

    actionable = [item for item in result.roadmap if item.gap_value > 0]
    if not actionable:
        lines.append("All benchmark skill requirements are satisfied.")
        return "\n".join(lines) + "\n"

    current_week: int | None = -1
    for step, item in enumerate(actionable, start=1):
        if item.scheduled_week != current_week:
            current_week = item.scheduled_week
            heading = f"## Week {current_week}" if current_week is not None else "## Unscheduled"
            lines.append(heading)
        lines.append(
            f"- [ ] **{step}. {item.skill_name}** "
            f"(level {item.effective_current_level} -> {item.required_level}, "
            f"{item.estimated_hours:.1f} h, priority {item.priority_score:.2f})"
        )
        lines.append(f"  - Rationale: {item.rationale}")
        if item.resources:
            first = item.resources[0]
            lines.append(f"  - Resource: [{first.title}]({first.url})")
    return "\n".join(lines) + "\n"
