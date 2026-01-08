#!/bin/bash
set -e

echo "🚀 Đang kiểm tra và cập nhật Database..."
alembic upgrade head

echo "🎬 Khởi động Server..."
exec "$@"