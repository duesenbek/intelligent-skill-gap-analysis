"""Tests for deterministic keyword and alias skill-name normalizer."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.engine import SkillNormalizer, load_taxonomy

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "role_profiles_v1.json"


@pytest.fixture(scope="module")
def normalizer() -> SkillNormalizer:
    bundle = load_taxonomy(DATA_PATH)
    return SkillNormalizer(bundle.skills, min_jaccard=0.5)


def test_exact_slug_name_and_alias(normalizer: SkillNormalizer) -> None:
    assert normalizer.normalize("sql-postgresql").matched_slug == "sql-postgresql"
    assert normalizer.normalize("sql-postgresql").method == "exact_slug"

    m_name = normalizer.normalize("FastAPI & REST API Design")
    assert m_name.matched_slug == "fastapi-rest-apis"
    assert m_name.method == "exact_name"

    m_alias = normalizer.normalize("  Postgres  ")
    assert m_alias.matched_slug == "sql-postgresql"
    assert m_alias.method == "exact_alias"
    assert m_alias.confidence == 0.95

    assert normalizer.normalize("flutter_bloc".replace("_", " ")).matched_slug == "flutter-state-management"


def test_token_jaccard_and_unmatched(normalizer: SkillNormalizer) -> None:
    fuzzy = normalizer.normalize("REST APIs with FastAPI")
    assert fuzzy.matched_slug == "fastapi-rest-apis"
    assert fuzzy.method == "token_jaccard"
    assert fuzzy.confidence >= 0.5

    unmatched = normalizer.normalize("Kubernetes Helm Terraform")
    assert unmatched.matched_slug is None
    assert unmatched.method == "unmatched"

    empty = normalizer.normalize("   ")
    assert empty.matched_slug is None
    assert empty.method == "unmatched"


def test_invalid_threshold_rejected() -> None:
    bundle = load_taxonomy(DATA_PATH)
    with pytest.raises(ValueError, match="min_jaccard"):
        SkillNormalizer(bundle.skills, min_jaccard=0.0)
