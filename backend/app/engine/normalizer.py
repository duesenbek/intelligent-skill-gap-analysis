"""Deterministic keyword and alias skill-name normalizer (PA1 Section 6.4)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from app.engine.types import SkillDefinition

TOKEN_RE = re.compile(r"[a-z0-9+#.]+")
MatchMethod = Literal["exact_slug", "exact_name", "exact_alias", "token_jaccard", "unmatched"]


def _normalize_text(value: str) -> str:
    return " ".join(TOKEN_RE.findall(value.lower()))


def _tokenize(value: str) -> frozenset[str]:
    return frozenset(TOKEN_RE.findall(value.lower()))


@dataclass(frozen=True)
class NormalizationMatch:
    raw_input: str
    matched_slug: str | None
    confidence: float
    method: MatchMethod


class SkillNormalizer:
    """Maps free-text skill strings to canonical CareerLens taxonomy slugs.

    Order of resolution (baseline rule from PA1 Section 6.4):
      1. Exact normalized slug match
      2. Exact normalized canonical name match
      3. Exact normalized alias match
      4. Token Jaccard overlap above ``min_jaccard`` threshold
      5. Unmatched (never silently guesses below threshold)
    """

    def __init__(
        self,
        skills: dict[str, SkillDefinition],
        min_jaccard: float = 0.5,
    ) -> None:
        if not (0.0 < min_jaccard <= 1.0):
            raise ValueError("min_jaccard must be in (0, 1].")
        self.min_jaccard = min_jaccard
        self._by_slug: dict[str, str] = {}
        self._by_name: dict[str, str] = {}
        self._by_alias: dict[str, str] = {}
        self._token_sets: list[tuple[str, frozenset[str]]] = []

        for slug, skill in skills.items():
            self._by_slug[_normalize_text(slug.replace("-", " "))] = slug
            self._by_slug[slug.lower()] = slug
            self._by_name[_normalize_text(skill.name)] = slug
            self._token_sets.append((slug, _tokenize(skill.name)))
            for alias in skill.aliases:
                norm_alias = _normalize_text(alias)
                self._by_alias[norm_alias] = slug
                self._token_sets.append((slug, _tokenize(alias)))

    def normalize(self, raw_input: str) -> NormalizationMatch:
        cleaned = _normalize_text(raw_input)
        raw_lower = raw_input.strip().lower()
        if not cleaned:
            return NormalizationMatch(raw_input, None, 0.0, "unmatched")

        if raw_lower in self._by_slug:
            return NormalizationMatch(raw_input, self._by_slug[raw_lower], 1.0, "exact_slug")
        if cleaned in self._by_slug:
            return NormalizationMatch(raw_input, self._by_slug[cleaned], 1.0, "exact_slug")
        if cleaned in self._by_name:
            return NormalizationMatch(raw_input, self._by_name[cleaned], 1.0, "exact_name")
        if cleaned in self._by_alias:
            return NormalizationMatch(raw_input, self._by_alias[cleaned], 0.95, "exact_alias")

        query_tokens = _tokenize(raw_input)
        best_slug: str | None = None
        best_score = 0.0
        for slug, candidate_tokens in self._token_sets:
            if not candidate_tokens:
                continue
            union_size = len(query_tokens | candidate_tokens)
            score = len(query_tokens & candidate_tokens) / union_size if union_size else 0.0
            if score > best_score or (
                score == best_score and best_slug is not None and slug < best_slug
            ):
                best_score = score
                best_slug = slug

        if best_slug is not None and best_score >= self.min_jaccard:
            return NormalizationMatch(
                raw_input, best_slug, round(best_score, 3), "token_jaccard"
            )
        return NormalizationMatch(raw_input, None, round(best_score, 3), "unmatched")

    def normalize_many(self, raw_items: list[str]) -> list[NormalizationMatch]:
        return [self.normalize(item) for item in raw_items]
