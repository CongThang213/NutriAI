"""
Unit tests for Ingredient Matcher Service (Milestone M9).

Covers:
- Text cleaning & quantity/unit stripping
- Preparation descriptor stripping
- Regional culinary synonym normalization
- Exact name matching
- Diacritic-insensitive matching
- Ambiguous term handling & multi-candidate ranking
- Unknown term protection (no false matches)
- Confidence classification
- Batch processing & performance
"""

import pytest

from app.services.ingredient_matcher_service import (
    IngredientMatcherService,
    REGIONAL_SYNONYMS,
    clean_ingredient_text,
    classify_confidence,
)


# ============================================================================
# 1. TEXT CLEANING & NORMALIZATION TESTS
# ============================================================================

def test_clean_quantity_prefixes():
    """Verify stripping of various numeric and unit prefixes."""
    assert clean_ingredient_text("200g thịt bò nạc") == "thịt bò nạc"
    assert clean_ingredient_text("200 g thịt bò") == "thịt bò"
    assert clean_ingredient_text("1 quả cà chua") == "cà chua"
    assert clean_ingredient_text("1/2 củ hành tây") == "hành tây"
    assert clean_ingredient_text("2 nhánh hành lá, cắt khúc") == "hành lá"
    assert clean_ingredient_text("1.5 kg tôm sú") == "tôm sú"
    assert clean_ingredient_text("3 muỗng canh nước mắm") == "nước mắm"
    assert clean_ingredient_text("100ml sữa tươi") == "sữa tươi"


def test_clean_preparation_descriptors():
    """Verify removal of preparation actions and culinary modifiers."""
    assert clean_ingredient_text("cà chua thái lát mỏng") == "cà chua"
    assert clean_ingredient_text("hành tây băm nhỏ") == "hành tây"
    assert clean_ingredient_text("hành lá cắt khúc") == "hành lá"
    assert clean_ingredient_text("ức gà luộc chín") == "ức gà"
    assert clean_ingredient_text("tỏi đập dập, băm nhỏ") == "tỏi"
    assert clean_ingredient_text("thịt ba chỉ thái mỏng") == "thịt ba chỉ"


def test_clean_preserves_genuine_nouns():
    """Ensure food names containing letters like 'g', 'l', 'c' are not corrupted."""
    assert clean_ingredient_text("gạo") == "gạo"
    assert clean_ingredient_text("200g gạo") == "gạo"
    assert clean_ingredient_text("lạc") == "đậu phộng"
    assert clean_ingredient_text("50g lạc") == "đậu phộng"
    assert clean_ingredient_text("lòng") == "lòng"
    assert clean_ingredient_text("100g lòng lợn") == "lòng heo"
    assert clean_ingredient_text("lúa") == "lúa"
    assert clean_ingredient_text("50g lúa mì") == "lúa mì"
    assert clean_ingredient_text("bắp cải") == "bắp cải"
    assert clean_ingredient_text("1 bắp cải") == "bắp cải"
    assert clean_ingredient_text("1/2 bắp cải tím") == "bắp cải tím"
    assert clean_ingredient_text("lá lốt") == "lá lốt"
    assert clean_ingredient_text("2 lá lốt") == "lá lốt"
    assert clean_ingredient_text("gà ta") == "gà ta"
    assert clean_ingredient_text("2 gà ta") == "gà ta"
    assert clean_ingredient_text("cá hồi") == "cá hồi"
    assert clean_ingredient_text("1 con cá lóc") == "cá lóc"
    assert clean_ingredient_text("1 ly nước") == "nước"


def test_clean_empty_and_whitespace():
    """Empty or whitespace strings return empty string."""
    assert clean_ingredient_text("") == ""
    assert clean_ingredient_text("   ") == ""
    assert clean_ingredient_text("\t\n") == ""


# ============================================================================
# 2. REGIONAL SYNONYM NORMALIZATION TESTS
# ============================================================================

def test_regional_synonym_dictionary_completeness():
    """Ensure core culinary synonyms are present in the dictionary."""
    expected_pairs = [
        ("thịt lợn", "thịt heo"),
        ("lợn", "heo"),
        ("ngô", "bắp"),
        ("lạc", "đậu phộng"),
        ("vừng", "mè"),
        ("mướp đắng", "khổ qua"),
        ("mì chính", "bột ngọt"),
        ("xì dầu", "nước tương"),
    ]
    for northern, southern in expected_pairs:
        assert northern in REGIONAL_SYNONYMS
        assert REGIONAL_SYNONYMS[northern] == southern


def test_clean_regional_synonyms():
    """Verify cleaner maps Northern culinary terms to standard DB equivalents."""
    assert clean_ingredient_text("thịt lợn") == "thịt heo"
    assert clean_ingredient_text("200g thịt lợn nạc") == "thịt heo nạc"
    assert clean_ingredient_text("1 bắp ngô ngọt") == "bắp ngọt"
    assert clean_ingredient_text("50g lạc rang") == "đậu phộng rang"
    assert clean_ingredient_text("vừng trắng") == "mè trắng"
    assert clean_ingredient_text("mướp đắng thái lát") == "khổ qua"
    assert clean_ingredient_text("1 thìa mì chính") == "bột ngọt"
    assert clean_ingredient_text("2 thìa xì dầu") == "nước tương"


# ============================================================================
# 3. CONFIDENCE CLASSIFICATION TESTS
# ============================================================================

def test_classify_confidence():
    """Verify deterministic confidence tiers."""
    assert classify_confidence(100.0, is_accepted=True) == "EXACT"
    assert classify_confidence(95.0, is_accepted=True) == "HIGH"
    assert classify_confidence(85.0, is_accepted=True) == "HIGH"
    assert classify_confidence(84.9, is_accepted=True) == "MEDIUM"
    assert classify_confidence(70.0, is_accepted=True) == "MEDIUM"
    assert classify_confidence(69.9, is_accepted=True) == "LOW"
    assert classify_confidence(50.0, is_accepted=True) == "LOW"
    assert classify_confidence(100.0, is_accepted=False) == "NONE"
    assert classify_confidence(80.0, is_accepted=False) == "NONE"


# ============================================================================
# 4. DATABASE-BACKED MATCHING TESTS
# ============================================================================

def test_match_exact(db_session):
    """Exact ingredient matches against verified Food records."""
    service = IngredientMatcherService(db=db_session)

    # Test tomato
    res_tomato = service.match_one("cà chua", limit=3)
    assert res_tomato.matched is True
    assert res_tomato.confidence in ("EXACT", "HIGH")
    assert res_tomato.best_match is not None
    assert "cà chua" in res_tomato.best_match.name_vi.lower()
    assert res_tomato.best_match.similarity_score >= 85.0

    # Test beef
    res_beef = service.match_one("thịt bò", limit=3)
    assert res_beef.matched is True
    assert res_beef.confidence in ("EXACT", "HIGH")
    assert res_beef.best_match is not None
    assert "bò" in res_beef.best_match.name_vi.lower()


def test_match_diacritics(db_session):
    """Unaccented input matches Vietnamese accented records."""
    service = IngredientMatcherService(db=db_session)

    res_tomato = service.match_one("ca chua", limit=3)
    assert res_tomato.matched is True
    assert res_tomato.best_match is not None
    assert "cà chua" in res_tomato.best_match.name_vi.lower()

    res_beef = service.match_one("thit bo", limit=3)
    assert res_beef.matched is True
    assert res_beef.best_match is not None
    assert "bò" in res_beef.best_match.name_vi.lower()


def test_match_regional_synonyms_live(db_session):
    """Regional synonyms match canonical DB food records without false positives."""
    service = IngredientMatcherService(db=db_session)

    # 'thịt lợn' -> 'thịt heo' (must not match 'thịt bò')
    res_pork = service.match_one("thịt lợn", limit=3)
    assert res_pork.matched is True
    assert res_pork.best_match is not None
    assert "heo" in res_pork.best_match.name_vi.lower()
    assert "bò" not in res_pork.best_match.name_vi.lower()

    # 'ngô' -> 'bắp' (must not match 'ngò rí')
    res_corn = service.match_one("ngô", limit=3)
    assert res_corn.matched is True
    assert res_corn.best_match is not None
    assert "bắp" in res_corn.best_match.name_vi.lower()
    assert "ngò" not in res_corn.best_match.name_vi.lower()

    # 'lạc' -> 'đậu phộng'
    res_peanut = service.match_one("lạc", limit=3)
    assert res_peanut.matched is True
    assert res_peanut.best_match is not None
    assert "phộng" in res_peanut.best_match.name_vi.lower() or "lạc" in res_peanut.best_match.name_vi.lower()

    # 'mướp đắng' -> 'khổ qua'
    res_bitter = service.match_one("mướp đắng", limit=3)
    assert res_bitter.matched is True
    assert res_bitter.best_match is not None
    assert "khổ qua" in res_bitter.best_match.name_vi.lower() or "mướp đắng" in res_bitter.best_match.name_vi.lower()


def test_match_preparation_and_quantities_live(db_session):
    """Input with quantity and preparation descriptors successfully matches base food."""
    service = IngredientMatcherService(db=db_session)

    res = service.match_one("200g thịt bò nạc, thái lát mỏng", limit=3)
    assert res.matched is True
    assert res.best_match is not None
    assert "bò" in res.best_match.name_vi.lower()
    assert res.cleaned_text == "thịt bò nạc"

    res_onion = service.match_one("1/2 củ hành tây băm nhỏ", limit=3)
    assert res_onion.matched is True
    assert res_onion.best_match is not None
    assert "hành tây" in res_onion.best_match.name_vi.lower()


def test_match_ambiguous_returns_multiple_candidates(db_session):
    """Generic or ambiguous ingredient text returns ranked candidates list."""
    service = IngredientMatcherService(db=db_session)

    res = service.match_one("đậu", limit=5, threshold=50)
    assert len(res.candidates) >= 2
    # Verify candidates are ranked in descending order of similarity score
    scores = [c.similarity_score for c in res.candidates]
    assert scores == sorted(scores, reverse=True)


def test_match_unknown_input_protection(db_session):
    """Obvious nonsense or non-existent input must NOT yield an accepted match."""
    service = IngredientMatcherService(db=db_session)

    res = service.match_one("xyz_khong_ton_tai_123", limit=3)
    assert res.matched is False
    assert res.confidence == "NONE"
    assert res.best_match is None


def test_match_empty_and_whitespace_live(db_session):
    """Empty and whitespace strings return matched=False and confidence=NONE."""
    service = IngredientMatcherService(db=db_session)

    res_empty = service.match_one("", limit=3)
    assert res_empty.matched is False
    assert res_empty.confidence == "NONE"
    assert res_empty.best_match is None
    assert res_empty.candidates == []

    res_ws = service.match_one("   \t   ", limit=3)
    assert res_ws.matched is False
    assert res_ws.confidence == "NONE"
    assert res_ws.best_match is None
    assert res_ws.candidates == []


def test_batch_match_efficiency(db_session):
    """Batch match processes multiple items, returns execution time, and reuses loaded records."""
    service = IngredientMatcherService(db=db_session)

    ingredients = [
        "200g thịt lợn nạc, thái lát mỏng",
        "1/2 củ hành tây băm nhỏ",
        "2 nhánh hành lá, cắt khúc",
        "xyz_khong_ton_tai_123",
        "1 quả cà chua",
    ]

    response = service.match_many(raw_texts=ingredients, limit=3)

    assert response.total_items == 5
    assert response.matched_count >= 3
    assert len(response.results) == 5
    assert response.execution_time_ms >= 0

    # Item 0: thịt lợn -> thịt heo
    assert response.results[0].matched is True
    assert "heo" in response.results[0].best_match.name_vi.lower()

    # Item 3: non-existent -> matched=False
    assert response.results[3].matched is False
    assert response.results[3].confidence == "NONE"
