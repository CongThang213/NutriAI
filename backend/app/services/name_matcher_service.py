"""
Shared name matching utilities for foods and recipes.

This module keeps fuzzy matching logic inside the backend so both
nutrition search and vision-facing search endpoints use the same rules.
"""

from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from typing import Generic, List, Optional, Sequence, Tuple, TypeVar
import re
import unicodedata


T = TypeVar("T")


def get_dynamic_threshold(query: str) -> int:
    """
    Choose a stricter threshold for shorter queries to reduce false positives.
    """
    length = len(normalize_text(query))

    if length <= 3:
        return 90
    if length <= 8:
        return 80
    return 72


@lru_cache(maxsize=4096)
def normalize_text(text: str) -> str:
    """
    Normalize Vietnamese/English food names for fuzzy matching.
    """
    if not text:
        return ""

    text = text.lower().strip()
    text = remove_diacritics(text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = text.replace("_", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


@lru_cache(maxsize=4096)
def remove_diacritics(text: str) -> str:
    """
    Remove Vietnamese diacritics while preserving readable ASCII output.
    """
    normalized = unicodedata.normalize("NFD", text)
    stripped = "".join(
        char for char in normalized
        if unicodedata.category(char) != "Mn"
    )
    return stripped.replace("đ", "d").replace("Đ", "D")


@lru_cache(maxsize=4096)
def sort_tokens(text: str) -> str:
    normalized = normalize_text(text)
    if not normalized:
        return ""
    return " ".join(sorted(normalized.split()))


@dataclass
class SearchHit(Generic[T]):
    item: T
    score: float
    matched_name: str


class NameMatcher:
    """
    Lightweight fuzzy matcher without adding a new runtime dependency.
    """

    def rank_candidates(
        self,
        query: str,
        candidates: Sequence[Tuple[Sequence[Optional[str]], T]],
        threshold: Optional[int] = None
    ) -> List[SearchHit[T]]:
        effective_threshold = threshold if threshold is not None else get_dynamic_threshold(query)
        hits: List[SearchHit[T]] = []

        for names, item in candidates:
            best_score = 0.0
            best_name = ""

            for name in names:
                if not name:
                    continue

                score = self._score_pair(query, name)
                if score > best_score:
                    best_score = score
                    best_name = name

            if best_name and best_score >= effective_threshold:
                hits.append(SearchHit(item=item, score=best_score, matched_name=best_name))

        hits.sort(
            key=lambda hit: (
                hit.score,
                -abs(len(normalize_text(hit.matched_name)) - len(normalize_text(query)))
            ),
            reverse=True
        )
        return hits

    def find_best_match(
        self,
        query: str,
        candidates: Sequence[Tuple[Sequence[Optional[str]], T]],
        threshold: Optional[int] = None
    ) -> Optional[SearchHit[T]]:
        matches = self.rank_candidates(query, candidates, threshold=threshold)
        return matches[0] if matches else None

    def get_top_matches(
        self,
        query: str,
        candidates: Sequence[Tuple[Sequence[Optional[str]], T]],
        top_k: int = 3,
        threshold: Optional[int] = None
    ) -> List[SearchHit[T]]:
        matches = self.rank_candidates(query, candidates, threshold=threshold)
        return matches[:top_k]

    def _score_pair(self, query: str, candidate: str) -> float:
        normalized_query = normalize_text(query)
        normalized_candidate = normalize_text(candidate)

        if not normalized_query or not normalized_candidate:
            return 0.0

        if normalized_query == normalized_candidate:
            return 100.0

        query_tokens = normalized_query.split()
        candidate_tokens = normalized_candidate.split()
        shared_tokens = set(query_tokens) & set(candidate_tokens)

        # Prevent false positives when a long multi-word query
        # is compared against a very short candidate name.
        if len(query_tokens) >= 3 and len(candidate_tokens) == 1:
            sequence_score = 0.0
        else:
            sequence_score = SequenceMatcher(
                None,
                normalized_query,
                normalized_candidate
            ).ratio() * 100

        orderless_score = SequenceMatcher(
            None,
            sort_tokens(query),
            sort_tokens(candidate)
        ).ratio() * 100

        overlap_score = 0.0
        if query_tokens and candidate_tokens:
            overlap_score = (
                len(shared_tokens) / max(len(query_tokens), len(candidate_tokens))
            ) * 100

        containment_score = 0.0

        # Only treat containment as a match when the query/candidate
        # boundaries are meaningful. Avoid substring false positives such
        # as "mo" being found inside "xyz_mon_an_khong_ton_tai_999".
        if normalized_query in normalized_candidate or normalized_candidate in normalized_query:
            shorter = min(len(normalized_query), len(normalized_candidate))
            longer = max(len(normalized_query), len(normalized_candidate))

            if len(query_tokens) == 1 and len(candidate_tokens) == 1:
                containment_score = 84.0 + ((shorter / longer) * 3.0)

            elif (
                normalized_candidate in normalized_query
                and candidate_tokens
                and all(token in query_tokens for token in candidate_tokens)
            ):
                containment_score = 92.0 + ((shorter / longer) * 6.0)

        startswith_score = 0.0
        if normalized_candidate.startswith(normalized_query) or normalized_query.startswith(normalized_candidate):
            startswith_score = 88.0 if len(query_tokens) == 1 and len(normalized_query) <= 4 else 94.0

        token_cover_score = 0.0
        if query_tokens and all(token in candidate_tokens for token in query_tokens):
            if len(query_tokens) == 1 and len(normalized_query) <= 4:
                token_cover_score = 0.0
            else:
                token_cover_score = 95.0

        return max(
            sequence_score * 0.95,
            orderless_score,
            overlap_score * 0.98,
            containment_score,
            startswith_score,
            token_cover_score
        )


name_matcher = NameMatcher()
