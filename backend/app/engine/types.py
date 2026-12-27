"""Typed domain models aligned with CareerLens OpenAPI 3.1 and PostgreSQL schema."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

ScoringMethod = Literal[
    "weighted_gap_v1",
    "unweighted_gap_v1",
    "evidence_adjusted_v1",
]
EvidenceType = Literal["self_reported", "evidence_linked", "quiz_checked"]
GapSeverity = Literal["critical", "moderate", "satisfied"]
CalibrationFlag = Literal[
    "aligned",
    "overestimated",
    "underestimated",
    "unverified_self_report",
    "unknown",
    "not_applicable",
]


class ValidationError(ValueError):
    """Raised when a taxonomy record, role profile, or rating violates invariants."""


class CycleError(ValidationError):
    """Raised when a skill prerequisite graph contains a self-loop or cycle."""


@dataclass(frozen=True)
class LearningResource:
    title: str
    url: str
    resource_type: str
    target_min_level: int
    target_max_level: int
    estimated_hours: float
    is_free: bool = True


@dataclass(frozen=True)
class SkillDefinition:
    slug: str
    name: str
    category: str
    description: str
    aliases: tuple[str, ...] = ()
    esco_hint: str | None = None
    rubric: dict[str, str] = field(default_factory=dict)
    resources: tuple[LearningResource, ...] = ()


@dataclass(frozen=True)
class RoleRequirement:
    skill_slug: str
    required_level: int
    importance_weight: float
    vacancy_sample_size: int
    vacancy_hit_count: int
    estimated_hours_per_level: float
    prerequisite_slugs: tuple[str, ...] = ()


@dataclass(frozen=True)
class RoleProfile:
    slug: str
    version: int
    title: str
    description: str
    seniority: str
    status: str
    requirements: tuple[RoleRequirement, ...]


@dataclass(frozen=True)
class TaxonomyBundle:
    schema_version: str
    data_status: str
    skills: dict[str, SkillDefinition]
    prerequisites: tuple[tuple[str, str], ...]
    role_profiles: dict[str, RoleProfile]


@dataclass(frozen=True)
class SkillRatingInput:
    skill_slug: str
    current_level: int | None
    is_unknown: bool = False
    evidence_type: EvidenceType = "self_reported"
    evidence_url: str | None = None
    verified_level: int | None = None


@dataclass(frozen=True)
class GapResultItem:
    skill_slug: str
    skill_name: str
    category: str
    required_level: int
    current_level: int | None
    effective_current_level: int
    is_unknown: bool
    evidence_type: EvidenceType
    importance_weight: float
    gap_value: int
    priority_score: float
    severity: GapSeverity
    roadmap_order: int
    estimated_hours: float
    scheduled_week: int | None
    calibration_flag: CalibrationFlag
    rationale: str
    prerequisite_slugs: tuple[str, ...]
    resources: tuple[LearningResource, ...]


@dataclass(frozen=True)
class AnalysisResult:
    role_slug: str
    role_title: str
    role_version: int
    scoring_method: ScoringMethod
    hours_per_week: float | None
    readiness_score: float
    critical_gap_count: int
    moderate_gap_count: int
    satisfied_count: int
    total_estimated_hours: float
    total_scheduled_weeks: int
    gaps_by_priority: tuple[GapResultItem, ...]
    roadmap: tuple[GapResultItem, ...]
