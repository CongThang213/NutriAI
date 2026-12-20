#!/bin/bash
set -e

echo "🚀 Đang kiểm tra và cập nhật Database..."
alembic upgrade head

# Tự nạp dữ liệu mẫu khi DB còn trống (chỉ bật cho môi trường dev/demo).
#   AUTO_SEED=true   -> nạp foods/recipes nếu bảng foods rỗng
#   SEED_ADMIN=true  -> tạo thêm tài khoản admin (xem scripts/seed_admin_user.py)
if [ "${ENVIRONMENT:-development}" = "production" ] && { [ "${AUTO_SEED:-false}" = "true" ] || [ "${SEED_ADMIN:-false}" = "true" ]; }; then
  echo "⛔ AUTO_SEED/SEED_ADMIN bị bỏ qua khi ENVIRONMENT=production."
elif [ "${AUTO_SEED:-false}" = "true" ]; then
  FOOD_COUNT=$(python - <<'PY'
from sqlalchemy import text
from app.database import SessionLocal
db = SessionLocal()
try:
    print(db.execute(text("SELECT count(*) FROM foods")).scalar())
finally:
    db.close()
PY
)
  if [ "$FOOD_COUNT" = "0" ]; then
    echo "🌱 Database trống - đang nạp dữ liệu mẫu..."
    if [ "${SEED_ADMIN:-false}" = "true" ]; then
      python -m scripts.seed_all
    else
      python -m scripts.seed_all --no-admin
    fi
  else
    echo "🌱 Đã có $FOOD_COUNT thực phẩm - bỏ qua seed."
  fi
fi

echo "🎬 Khởi động Server..."
exec "$@"
