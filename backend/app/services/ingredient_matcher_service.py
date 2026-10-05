"""
Ingredient Matcher Service

Converts raw ingredient text into ranked canonical Food candidates from NutriAI's
verified Food database with Vietnamese regional synonym mapping and text cleaning.
"""

from __future__ import annotations

import re
import time
from typing import Dict, List, Optional, Sequence, Tuple
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.food import Food
from app.services.name_matcher_service import (
    NameMatcher,
    SearchHit,
    get_dynamic_threshold,
    name_matcher,
    normalize_text,
    remove_diacritics,
)
from app.schemas.ingredient import (
    IngredientCandidate,
    IngredientMatchItemResult,
    IngredientMatchResponse,
    NutritionPer100g,
)


# ============================================================================
# 1. CENTRALIZED REGIONAL CULINARY SYNONYMS
# ============================================================================
# Maps common Northern/Southern Vietnamese culinary terms to canonical DB terms.
# Database primarily uses Southern/standard terms (e.g. Thịt heo, Bắp, Đậu phộng).
REGIONAL_SYNONYMS: Dict[str, str] = {
    # Pork (Northern: thịt lợn -> Southern/DB: thịt heo)
    "thịt lợn": "thịt heo",
    "thit lon": "thit heo",
    "lợn": "heo",
    "lon": "heo",
    # Corn (Northern: ngô -> Southern/DB: bắp)
    "bắp ngô": "bắp",
    "bap ngo": "bap",
    "ngô": "bắp",
    "ngo": "bap",
    # Peanut (Northern: lạc -> Southern/DB: đậu phộng)
    "lạc": "đậu phộng",
    "lac": "dau phong",
    # Sesame (Northern: vừng -> Southern/DB: mè)
    "vừng": "mè",
    "vung": "me",
    # Bitter melon (Northern: mướp đắng -> Southern/DB: khổ qua)
    "mướp đắng": "khổ qua",
    "muop dang": "kho qua",
    # MSG (Northern: mì chính -> Southern/DB: bột ngọt)
    "mì chính": "bột ngọt",
    "mi chinh": "bot ngot",
    # Soy sauce (Northern: xì dầu -> Southern/DB: nước tương)
    "xì dầu": "nước tương",
    "xi dau": "nuoc tuong",
    # Green onion (Northern: hành hoa -> Southern/DB: hành lá)
    "hành hoa": "hành lá",
    "hanh hoa": "hanh la",
    # Pineapple (Northern: dứa -> Southern/DB: thơm / khóm)
    "dứa": "thơm",
    "dua": "thom",
    # Coriander (Northern: rau mùi -> Southern/DB: ngò rí)
    "rau mùi": "ngò rí",
    "rau mui": "ngo ri",
}


# ============================================================================
# 2. INGREDIENT TEXT CLEANING REGEX RULES
# ============================================================================

# Vietnamese units and classifiers for leading quantities
# Enforce word boundary / whitespace after the unit so single-letter units (e.g. 'g', 'l')
# do not erroneously strip the first letter of words like 'gà', 'gạo', 'lá', 'lợn'.
_UNITS_AND_CLASSIFIERS = (
    r"(?:"
    r"kilogram|kg|gram|gam|g|mililit|ml|lít|lit|ly|l|"
    r"muỗng\s+canh|muỗng\s+cà\s+phê|thìa\s+canh|thìa\s+cà\s+phê|muỗng|thìa|"
    r"chén|bát|dĩa|đĩa|tô|"
    r"quả|trái|củ|nhánh|tép|lát|khúc|miếng|gói|lon|hộp|con|bó|cây|phần|khẩu\s+phần"
    r")(?:\s+|$)"
)
_NUMBER_PATTERN = r"(?:\d+(?:[.,/]\d+)?|\d+\s*/\s*\d+)"

_LEADING_QUANTITY_PATTERN = re.compile(
    rf"^\s*[-*•]?\s*(?:{_NUMBER_PATTERN}\s*(?:{_UNITS_AND_CLASSIFIERS})?|(?:quả|trái|củ|nhánh|tép)\s+)",
    re.IGNORECASE,
)

# Common preparation and culinary descriptors to strip when isolating food names
_PREP_DESCRIPTORS_PATTERNS = [
    # 3-word combinations first
    re.compile(r"\b(?:thái\s+lát\s+mỏng|thái\s+hạt\s+lựu|bổ\s+múi\s+cau|cắt\s+khúc\s+ngắn)\b", re.IGNORECASE),
    # 2-word combinations
    re.compile(
        r"\b(?:thái|cắt|chặt|băm|xay|nghiền|xắt|bổ|đập|rửa|luộc|phi|nướng|rán|chiên|xào|gọt|tách|lột|hấp)\s+"
        r"(?:lát\s+mỏng|lát|mỏng|nhỏ|nhuyễn|khúc|hạt\s+lựu|sợi|chỉ|dập|sạch|chín|thơm|vàng|sơ|giòn|vỏ|hạt|sẵn)\b",
        re.IGNORECASE,
    ),
    # Standalone descriptors
    re.compile(
        r"\b(?:thái\s+lát|thái\s+mỏng|băm\s+nhỏ|xay\s+nhuyễn|cắt\s+khúc|đập\s+dập|gọt\s+vỏ|rửa\s+sạch|luộc\s+chín|phi\s+thơm)\b",
        re.IGNORECASE,
    ),
    re.compile(r"\b(?:không\s+đường|ít\s+đường|nguyên\s+chất)\b", re.IGNORECASE),
]

_PUNCTUATION_PATTERN = re.compile(r"[,;:\(\)\[\]\{\}\-–—\"\'\.\?\!/\\+*•~]")
_WHITESPACE_PATTERN = re.compile(r"\s+")


def clean_ingredient_text(raw_text: str) -> str:
    """
    Clean and normalize raw ingredient text to isolate the canonical food noun.

    Transformations:
    1. Strip leading bullets, numbers, fractions, and measurement units.
    2. Strip common Vietnamese culinary preparation words (e.g. thái lát, băm nhỏ).
    3. Remove punctuation and collapse redundant whitespace.
    4. Replace regional culinary synonyms (e.g. thịt lợn -> thịt heo).
    """
    if not raw_text or not raw_text.strip():
        return ""

    text = raw_text.strip()

    # 1. Strip leading quantity / units (e.g. "200g ", "1/2 củ ", "1 quả ")
    text = _LEADING_QUANTITY_PATTERN.sub("", text)

    # 2. Strip preparation descriptors (e.g. "thái lát mỏng", "băm nhỏ")
    for pat in _PREP_DESCRIPTORS_PATTERNS:
        text = pat.sub(" ", text)

    # 3. Strip punctuation
    text = _PUNCTUATION_PATTERN.sub(" ", text)
    text = _WHITESPACE_PATTERN.sub(" ", text).strip()

    # 4. Regional culinary synonym mapping
    normalized_for_synonyms = text.lower()
    for syn, target in REGIONAL_SYNONYMS.items():
        pattern = r"\b" + re.escape(syn) + r"\b"
        normalized_for_synonyms = re.sub(pattern, target, normalized_for_synonyms)

    result = _WHITESPACE_PATTERN.sub(" ", normalized_for_synonyms).strip()

    # If aggressive cleaning emptied the string, fallback to original stripped text
    if not result:
        return raw_text.strip().lower()

    return result


def classify_confidence(score: float, is_accepted: bool) -> str:
    """
    Determine deterministic confidence tier based on numeric similarity score.
    Returns: EXACT, HIGH, MEDIUM, LOW, or NONE.
    """
    if not is_accepted:
        return "NONE"

    if score >= 100.0:
        return "EXACT"
    if score >= 85.0:
        return "HIGH"
    if score >= 70.0:
        return "MEDIUM"
    return "LOW"


# ============================================================================
# 3. INGREDIENT MATCHER SERVICE
# ============================================================================

class IngredientMatcherService:
    """
    High-performance, deterministic ingredient matching service.
    Reuses existing NameMatcher and verified Food models.
    """

    # Acceptance threshold constants
    DEFAULT_MIN_THRESHOLD = 65  # Baseline minimum threshold for ingredient matching
    CONFIDENT_THRESHOLD = 70    # Minimum score for a match to be considered accepted

    def __init__(self, db: Session, matcher: Optional[NameMatcher] = None):
        self.db = db
        self.matcher = matcher or name_matcher

    def _get_verified_food_candidates(self) -> List[Tuple[Tuple[str, Optional[str]], Food]]:
        """
        Load all verified, non-deleted foods from database once for in-memory matching.
        """
        foods = (
            self.db.query(Food)
            .filter(Food.is_deleted == False, Food.is_verified == True)
            .all()
        )
        return [((food.name_vi, food.name_en), food) for food in foods]

    def _format_candidate(
        self,
        food: Food,
        score: float,
        matched_name: str,
        confidence: str
    ) -> IngredientCandidate:
        """Format Food model into an IngredientCandidate schema"""
        return IngredientCandidate(
            food_id=str(food.food_id),
            name_vi=food.name_vi,
            name_en=food.name_en,
            category=food.category,
            similarity_score=round(float(score), 1),
            matched_name=matched_name,
            confidence=confidence,
            nutrition_per_100g=NutritionPer100g(
                calories=float(food.calories_per_100g or 0),
                protein_g=float(food.protein_per_100g or 0),
                carbs_g=float(food.carbs_per_100g or 0),
                fat_g=float(food.fat_per_100g or 0),
            ),
        )

    def match_one(
        self,
        raw_text: str,
        limit: int = 3,
        threshold: Optional[int] = None,
        cached_candidates: Optional[Sequence[Tuple[Sequence[Optional[str]], Food]]] = None,
    ) -> IngredientMatchItemResult:
        """
        Match a single raw ingredient string to verified Food records.
        """
        cleaned = clean_ingredient_text(raw_text)

        if not cleaned:
            return IngredientMatchItemResult(
                raw_text=raw_text,
                cleaned_text="",
                matched=False,
                confidence="NONE",
                best_match=None,
                candidates=[],
            )

        candidates = (
            cached_candidates
            if cached_candidates is not None
            else self._get_verified_food_candidates()
        )

        effective_threshold = (
            threshold
            if threshold is not None
            else self.DEFAULT_MIN_THRESHOLD
        )

        # Execute ranking using NameMatcher
        hits = self.matcher.get_top_matches(
            query=cleaned,
            candidates=candidates,
            top_k=limit,
            threshold=effective_threshold,
        )

        # Fallback: if no hits with cleaned query, try with raw text if different
        if not hits and normalize_text(cleaned) != normalize_text(raw_text):
            hits = self.matcher.get_top_matches(
                query=raw_text,
                candidates=candidates,
                top_k=limit,
                threshold=effective_threshold,
            )

        if not hits:
            return IngredientMatchItemResult(
                raw_text=raw_text,
                cleaned_text=cleaned,
                matched=False,
                confidence="NONE",
                best_match=None,
                candidates=[],
            )

        best_hit = hits[0]
        # An accepted match must meet the acceptance boundary
        is_accepted = (
            best_hit.score >= effective_threshold
            and best_hit.score >= self.CONFIDENT_THRESHOLD
        )

        overall_confidence = classify_confidence(best_hit.score, is_accepted)

        formatted_candidates: List[IngredientCandidate] = []
        for hit in hits:
            hit_conf = classify_confidence(hit.score, is_accepted=True)
            formatted_candidates.append(
                self._format_candidate(
                    food=hit.item,
                    score=hit.score,
                    matched_name=hit.matched_name,
                    confidence=hit_conf,
                )
            )

        best_match = formatted_candidates[0] if is_accepted else None

        return IngredientMatchItemResult(
            raw_text=raw_text,
            cleaned_text=cleaned,
            matched=is_accepted,
            confidence=overall_confidence,
            best_match=best_match,
            candidates=formatted_candidates,
        )

    def match_many(
        self,
        raw_texts: Sequence[str],
        limit: int = 3,
        threshold: Optional[int] = None,
    ) -> IngredientMatchResponse:
        """
        Batch match multiple ingredient strings.
        Queries verified foods from PostgreSQL exactly once to optimize performance.
        """
        start_time = time.time()

        # Load verified foods once for the entire batch
        food_candidates = self._get_verified_food_candidates()

        results: List[IngredientMatchItemResult] = []
        matched_count = 0

        for raw in raw_texts:
            item_result = self.match_one(
                raw_text=raw,
                limit=limit,
                threshold=threshold,
                cached_candidates=food_candidates,
            )
            if item_result.matched:
                matched_count += 1
            results.append(item_result)

        exec_time = int((time.time() - start_time) * 1000)

        return IngredientMatchResponse(
            total_items=len(raw_texts),
            matched_count=matched_count,
            execution_time_ms=exec_time,
            results=results,
        )
