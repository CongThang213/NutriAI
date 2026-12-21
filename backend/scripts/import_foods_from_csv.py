"""
Import additional foods from CSV into foods + default food_servings.

Usage:
    python -m scripts.import_foods_from_csv --csv backend/scripts/data/extra_foods_vi_en.csv
    python -m scripts.import_foods_from_csv --csv backend/scripts/data/extra_foods_vi_en.csv --dry-run

CSV columns (required):
- name_vi
- category
- calories_per_100g

CSV columns (optional):
- name_en, description, cuisine_type
- protein_per_100g, carbs_per_100g, fat_per_100g
- source (admin|usda|user_submitted), is_verified (true/false)
- default_serving_label, default_serving_grams
"""

from __future__ import annotations

import argparse
import csv
import logging
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models.food import Food, FoodServing

logger = logging.getLogger(__name__)


ALLOWED_SOURCES = {"admin", "usda", "user_submitted"}
DEFAULT_SOURCE = "admin"


def _to_decimal(value: str | None, *, fallback: Decimal = Decimal("0")) -> Decimal:
    if value is None or str(value).strip() == "":
        return fallback
    try:
        return Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Invalid numeric value: '{value}'") from exc


def _to_bool(value: str | None, *, fallback: bool = False) -> bool:
    if value is None:
        return fallback
    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "yes", "y"}:
        return True
    if normalized in {"0", "false", "no", "n"}:
        return False
    return fallback


def _clean_text(value: str | None, *, fallback: str | None = None) -> str | None:
    if value is None:
        return fallback
    cleaned = str(value).strip()
    if not cleaned:
        return fallback
    return cleaned


def _normalize_row_keys(row: dict) -> dict:
    """Normalize CSV headers (trim spaces, remove BOM)."""
    normalized = {}
    for key, value in row.items():
        if key is None:
            continue
        clean_key = str(key).replace("\ufeff", "").strip()
        normalized[clean_key] = value
    return normalized


def _upsert_food(db, row: dict, *, dry_run: bool) -> tuple[bool, bool]:
    """Return (created, updated)."""
    name_vi = _clean_text(row.get("name_vi"))
    category = _clean_text(row.get("category"))
    calories = _to_decimal(row.get("calories_per_100g"))

    if not name_vi:
        raise ValueError("Missing required field: name_vi")
    if not category:
        raise ValueError("Missing required field: category")

    source = _clean_text(row.get("source"), fallback=DEFAULT_SOURCE) or DEFAULT_SOURCE
    if source not in ALLOWED_SOURCES:
        source = DEFAULT_SOURCE

    defaults = {
        "name_vi": name_vi,
        "name_en": _clean_text(row.get("name_en")),
        "description": _clean_text(row.get("description"), fallback=f"Dữ liệu dinh dưỡng cho {name_vi}"),
        "category": category,
        "cuisine_type": _clean_text(row.get("cuisine_type"), fallback="vietnamese"),
        "calories_per_100g": calories,
        "protein_per_100g": _to_decimal(row.get("protein_per_100g")),
        "carbs_per_100g": _to_decimal(row.get("carbs_per_100g")),
        "fat_per_100g": _to_decimal(row.get("fat_per_100g")),
        "source": source,
        "is_verified": _to_bool(row.get("is_verified"), fallback=False),
        "is_deleted": False,
    }

    food = db.query(Food).filter(Food.name_vi == name_vi).first()
    created = food is None
    updated = False

    if created:
        food = Food(**defaults)
        if not dry_run:
            db.add(food)
            db.flush()
    else:
        for key, value in defaults.items():
            current_value = getattr(food, key)
            if current_value != value:
                setattr(food, key, value)
                updated = True

    serving_label = _clean_text(row.get("default_serving_label"), fallback="100g")
    serving_grams = _to_decimal(row.get("default_serving_grams"), fallback=Decimal("100"))

    if created:
        if not dry_run:
            db.add(
                FoodServing(
                    food_id=food.food_id,
                    description=serving_label,
                    serving_size_g=serving_grams,
                    is_default=True,
                )
            )
    else:
        default_serving = (
            db.query(FoodServing)
            .filter(FoodServing.food_id == food.food_id, FoodServing.is_default.is_(True))
            .first()
        )
        if default_serving:
            if default_serving.description != serving_label:
                default_serving.description = serving_label
                updated = True
            if Decimal(str(default_serving.serving_size_g)) != serving_grams:
                default_serving.serving_size_g = serving_grams
                updated = True
        elif not dry_run:
            db.add(
                FoodServing(
                    food_id=food.food_id,
                    description=serving_label,
                    serving_size_g=serving_grams,
                    is_default=True,
                )
            )
            updated = True

    if not dry_run:
        db.commit()

    return created, updated


def import_from_csv(csv_path: Path, *, dry_run: bool = False) -> None:
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    created_count = 0
    updated_count = 0
    skipped_count = 0

    db = SessionLocal()
    try:
        # Fail early if DB is unreachable.
        db.execute(text("SELECT 1"))

        with csv_path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for idx, row in enumerate(reader, start=2):
                try:
                    normalized_row = _normalize_row_keys(row)
                    created, updated = _upsert_food(db, normalized_row, dry_run=dry_run)
                    created_count += int(created)
                    updated_count += int(updated and not created)
                    if not created and not updated:
                        skipped_count += 1
                except Exception as exc:
                    if not dry_run:
                        db.rollback()
                    logger.error("Row %s failed: %s", idx, exc)
                    skipped_count += 1
    except Exception as exc:
        raise RuntimeError(
            "Cannot connect to database. If running locally, set DATABASE_URL or run inside backend container."
        ) from exc
    finally:
        db.close()

    logger.info(
        "Import finished (dry_run=%s): created=%s updated=%s skipped=%s",
        dry_run,
        created_count,
        updated_count,
        skipped_count,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Import foods from CSV")
    parser.add_argument("--csv", required=True, help="Path to CSV file")
    parser.add_argument("--dry-run", action="store_true", help="Validate without writing to DB")
    return parser.parse_args()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
    args = parse_args()
    import_from_csv(Path(args.csv), dry_run=args.dry_run)


if __name__ == "__main__":
    main()
