"""Load and validate CareerLens skill taxonomy and role-profile JSON files."""

from __future__ import annotations

import json
import re
from pathlib import Path

from app.engine.types import (
    CycleError,
    LearningResource,
    RoleProfile,
    RoleRequirement,
    SkillDefinition,
    TaxonomyBundle,
    ValidationError,
)

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ALLOWED_SENIORITY = {"intern", "junior", "middle", "senior"}
ALLOWED_STATUS = {"draft", "published", "archived"}


def validate_dag(
    nodes: set[str], edges: list[tuple[str, str]] | tuple[tuple[str, str], ...]
) -> list[str]:
    """Validate that (skill, prerequisite) edges form a DAG using Kahn's algorithm.

    Returns a deterministic topological order (prerequisites before dependents).
    Raises CycleError if a self-loop or transitive cycle is detected.
    """
    adj: dict[str, list[str]] = {n: [] for n in nodes}
    indegree: dict[str, int] = {n: 0 for n in nodes}
    seen_edges: set[tuple[str, str]] = set()

    for skill, prereq in edges:
        if skill not in nodes or prereq not in nodes:
            raise ValidationError(
                f"Prerequisite edge ({skill!r}, {prereq!r}) references unknown skill."
            )
        if skill == prereq:
            raise CycleError(f"Self-loop detected on skill {skill!r}.")
        if (skill, prereq) in seen_edges:
            continue
        seen_edges.add((skill, prereq))
        adj[prereq].append(skill)
        indegree[skill] += 1

    ready = sorted(n for n, deg in indegree.items() if deg == 0)
    order: list[str] = []

    while ready:
        current = ready.pop(0)
        order.append(current)
        for nxt in sorted(adj[current]):
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                ready.append(nxt)
                ready.sort()

    if len(order) != len(nodes):
        cyclic = sorted(n for n, deg in indegree.items() if deg > 0)
        raise CycleError(f"Cycle detected in prerequisite graph involving: {cyclic}")

    return order


def validate_role_profile(
    profile: RoleProfile, skills: dict[str, SkillDefinition]
) -> None:
    """Verify all schema invariants matching PostgreSQL CHECK constraints."""
    if not SLUG_RE.match(profile.slug):
        raise ValidationError(f"Invalid role slug: {profile.slug!r}")
    if profile.version < 1:
        raise ValidationError(f"Role version must be >= 1, got {profile.version}")
    if profile.seniority not in ALLOWED_SENIORITY:
        raise ValidationError(f"Invalid seniority: {profile.seniority!r}")
    if profile.status not in ALLOWED_STATUS:
        raise ValidationError(f"Invalid status: {profile.status!r}")
    if not profile.requirements:
        raise ValidationError(f"Role {profile.slug!r} must define at least one skill.")

    seen: set[str] = set()
    for req in profile.requirements:
        if req.skill_slug not in skills:
            raise ValidationError(
                f"Role {profile.slug!r} references unknown skill {req.skill_slug!r}"
            )
        if req.skill_slug in seen:
            raise ValidationError(
                f"Duplicate requirement for {req.skill_slug!r} in {profile.slug!r}"
            )
        seen.add(req.skill_slug)

        if not (1 <= req.required_level <= 5):
            raise ValidationError(
                f"required_level must be 1..5 for {req.skill_slug!r}, got {req.required_level}"
            )
        if not (0.0 < req.importance_weight <= 1.0):
            raise ValidationError(
                f"importance_weight must be in (0, 1] for {req.skill_slug!r}, "
                f"got {req.importance_weight}"
            )
        if req.vacancy_sample_size <= 0:
            raise ValidationError(
                f"vacancy_sample_size must be > 0 for {req.skill_slug!r}"
            )
        if not (0 <= req.vacancy_hit_count <= req.vacancy_sample_size):
            raise ValidationError(
                f"vacancy_hit_count out of range for {req.skill_slug!r}: "
                f"{req.vacancy_hit_count}/{req.vacancy_sample_size}"
            )
        if req.estimated_hours_per_level <= 0:
            raise ValidationError(
                f"estimated_hours_per_level must be > 0 for {req.skill_slug!r}"
            )

    local_edges: list[tuple[str, str]] = []
    for req in profile.requirements:
        for prereq in req.prerequisite_slugs:
            if prereq in seen:
                local_edges.append((req.skill_slug, prereq))
    validate_dag(seen, local_edges)


def load_taxonomy(path: str | Path) -> TaxonomyBundle:
    """Parse and validate a taxonomy JSON bundle from disk."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))

    skills: dict[str, SkillDefinition] = {}
    for entry in raw.get("skills", []):
        slug = entry["slug"]
        if not SLUG_RE.match(slug):
            raise ValidationError(f"Invalid skill slug: {slug!r}")
        if slug in skills:
            raise ValidationError(f"Duplicate skill slug: {slug!r}")
        resources = tuple(
            LearningResource(
                title=r["title"],
                url=r["url"],
                resource_type=r["resource_type"],
                target_min_level=int(r["target_min_level"]),
                target_max_level=int(r["target_max_level"]),
                estimated_hours=float(r["estimated_hours"]),
                is_free=bool(r.get("is_free", True)),
            )
            for r in entry.get("resources", [])
        )
        for res in resources:
            if not res.url.startswith(("http://", "https://")):
                raise ValidationError(f"Invalid resource URL for {slug!r}: {res.url!r}")
            if not (1 <= res.target_min_level <= res.target_max_level <= 5):
                raise ValidationError(f"Invalid resource level band for {slug!r}")
            if res.estimated_hours <= 0:
                raise ValidationError(f"Resource estimated_hours must be > 0 for {slug!r}")

        skills[slug] = SkillDefinition(
            slug=slug,
            name=entry["name"],
            category=entry["category"],
            description=entry["description"],
            aliases=tuple(entry.get("aliases", ())),
            esco_hint=entry.get("esco_hint"),
            rubric=dict(entry.get("rubric", {})),
            resources=resources,
        )

    prereq_tuples: list[tuple[str, str]] = [
        (edge["skill_slug"], edge["prerequisite_skill_slug"])
        for edge in raw.get("prerequisites", [])
    ]
    validate_dag(set(skills.keys()), prereq_tuples)

    prereq_map: dict[str, list[str]] = {slug: [] for slug in skills}
    for skill_slug, prereq_slug in prereq_tuples:
        prereq_map[skill_slug].append(prereq_slug)

    role_profiles: dict[str, RoleProfile] = {}
    for p in raw.get("role_profiles", []):
        reqs = tuple(
            RoleRequirement(
                skill_slug=r["skill_slug"],
                required_level=int(r["required_level"]),
                importance_weight=float(r["importance_weight"]),
                vacancy_sample_size=int(r["vacancy_sample_size"]),
                vacancy_hit_count=int(r["vacancy_hit_count"]),
                estimated_hours_per_level=float(r["estimated_hours_per_level"]),
                prerequisite_slugs=tuple(
                    r.get("prerequisite_slugs", prereq_map.get(r["skill_slug"], []))
                ),
            )
            for r in p["requirements"]
        )
        profile = RoleProfile(
            slug=p["slug"],
            version=int(p["version"]),
            title=p["title"],
            description=p["description"],
            seniority=p["seniority"],
            status=p["status"],
            requirements=reqs,
        )
        validate_role_profile(profile, skills)
        if profile.slug in role_profiles:
            raise ValidationError(f"Duplicate role profile slug: {profile.slug!r}")
        role_profiles[profile.slug] = profile

    return TaxonomyBundle(
        schema_version=raw.get("schema_version", "1.0"),
        data_status=raw.get("data_status", "unknown"),
        skills=skills,
        prerequisites=tuple(prereq_tuples),
        role_profiles=role_profiles,
    )
