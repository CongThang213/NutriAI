"""
Seed toàn bộ dữ liệu mẫu cho một database trống (đã chạy `alembic upgrade head`).

Chạy từ thư mục backend:
    python -m scripts.seed_all                # nạp dữ liệu + tạo tài khoản admin
    python -m scripts.seed_all --no-admin     # bỏ qua tạo admin
    python -m scripts.seed_all --with-test-users

Các script con đều idempotent nên có thể chạy lại an toàn.
Thứ tự quan trọng: recipe_ingredients cần foods; presets cần recipes.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]

STEPS = [
    ("Foods (cơ sở dữ liệu thực phẩm)", ["scripts.seed_foods"]),
    ("Foods bổ sung (CSV 1)", ["scripts.import_foods_from_csv", "--csv", "scripts/data/extra_foods_vi_en.csv"]),
    ("Foods bổ sung (CSV 2)", ["scripts.import_foods_from_csv", "--csv", "scripts/data/extra_foods_vi_en_batch2.csv"]),
    ("Food servings", ["scripts.seed_food_servings"]),
    ("Portion presets (nguyên liệu)", ["scripts.seed_portion_presets"]),
    ("Recipes", ["scripts.seed_recipe"]),
    ("Recipe ingredients + dinh dưỡng", ["scripts.seed_recipe_ingredients"]),
    ("Recipes batch 2", ["scripts.seed_extra_recipes_batch2"]),
    ("Recipes batch 3", ["scripts.seed_extra_recipes_batch3"]),
    ("Recipes theo mục tiêu (batch 4)", ["scripts.seed_goal_recipes_batch4"]),
    ("Bộ dữ liệu món Việt cốt lõi", ["scripts.seed_vietnamese_core_dataset"]),
    ("Portion presets (món ăn)", ["scripts.seed_recipe_portion_presets"]),
]


def run(label: str, module_and_args: list[str]) -> None:
    print(f"\n=== {label} ===", flush=True)
    started = time.time()
    result = subprocess.run([sys.executable, "-m", *module_and_args], cwd=BACKEND_DIR)
    if result.returncode != 0:
        print(f"\n[FAIL] {label} (exit {result.returncode}). Dừng seed.", file=sys.stderr)
        sys.exit(result.returncode)
    print(f"[OK] {label} ({time.time() - started:.1f}s)", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed all NutriAI sample data")
    parser.add_argument("--no-admin", action="store_true", help="Không tạo tài khoản admin")
    parser.add_argument("--with-test-users", action="store_true", help="Tạo thêm test1..test4@nutriai.com")
    args = parser.parse_args()

    steps = list(STEPS)
    if not args.no_admin:
        steps.append(("Tài khoản admin", ["scripts.seed_admin_user"]))
    if args.with_test_users:
        steps.append(("Tài khoản test", ["scripts.seed_test_users"]))

    for label, cmd in steps:
        run(label, cmd)

    print("\nHoàn tất seed dữ liệu.")


if __name__ == "__main__":
    main()
