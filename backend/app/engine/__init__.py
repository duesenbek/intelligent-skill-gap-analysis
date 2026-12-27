"""CareerLens deterministic skill-gap analysis and recommendation engine."""

from app.engine.analyzer import (
    compare_analyses,
    compute_gap_analysis,
    export_roadmap_markdown,
    topological_priority_order,
)
from app.engine.evaluation import (
    BenchmarkSummary,
    benchmark_latency,
    evaluate_profiles,
    kendall_tau_b,
    prerequisite_violations,
)
from app.engine.loader import load_taxonomy, validate_role_profile
from app.engine.normalizer import NormalizationMatch, SkillNormalizer
from app.engine.types import (
    AnalysisResult,
    CalibrationFlag,
    CycleError,
    EvidenceType,
    GapResultItem,
    GapSeverity,
    LearningResource,
    RoleProfile,
    RoleRequirement,
    ScoringMethod,
    SkillDefinition,
    SkillRatingInput,
    TaxonomyBundle,
    ValidationError,
)

__all__ = [
    "AnalysisResult",
    "BenchmarkSummary",
    "CalibrationFlag",
    "CycleError",
    "EvidenceType",
    "GapResultItem",
    "GapSeverity",
    "LearningResource",
    "NormalizationMatch",
    "RoleProfile",
    "RoleRequirement",
    "ScoringMethod",
    "SkillDefinition",
    "SkillNormalizer",
    "SkillRatingInput",
    "TaxonomyBundle",
    "ValidationError",
    "benchmark_latency",
    "compare_analyses",
    "compute_gap_analysis",
    "evaluate_profiles",
    "export_roadmap_markdown",
    "kendall_tau_b",
    "load_taxonomy",
    "prerequisite_violations",
    "topological_priority_order",
    "validate_role_profile",
]
