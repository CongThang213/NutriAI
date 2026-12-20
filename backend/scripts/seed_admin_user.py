"""
NutriAI - Admin User Seed Script

Creates or updates a reusable admin account for testing/demo.
"""

import os
import sys
from pathlib import Path

# Setup import path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models.user import User, UserProfile
from app.utils.security import get_password_hash


ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@nutriai.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin123!")  # chỉ dùng cho dev/demo
ADMIN_FULL_NAME = "NutriAI Admin"


def _refuse_default_password_in_production():
    """Never create an admin with the well-known default password in production."""
    from app.config import settings

    if settings.ENVIRONMENT == "production" and not os.getenv("ADMIN_PASSWORD"):
        print("REFUSED: production requires ADMIN_PASSWORD (and ADMIN_EMAIL) to be set explicitly.")
        sys.exit(1)


def seed_admin_user():
    _refuse_default_password_in_production()
    db = SessionLocal()

    try:
        existing = db.query(User).filter(User.email == ADMIN_EMAIL).first()

        if existing:
            existing.password_hash = get_password_hash(ADMIN_PASSWORD)
            existing.full_name = ADMIN_FULL_NAME
            existing.is_active = True
            existing.is_admin = True
            existing.email_verified = True

            profile = db.query(UserProfile).filter(UserProfile.user_id == existing.user_id).first()
            if profile:
                profile.language = profile.language or "vi"
                profile.timezone = profile.timezone or "Asia/Ho_Chi_Minh"
            else:
                db.add(
                    UserProfile(
                        user_id=existing.user_id,
                        language="vi",
                        timezone="Asia/Ho_Chi_Minh",
                    )
                )

            db.commit()
            admin_id = existing.user_id
            print(f"UPDATED admin account: {ADMIN_EMAIL}")
            return admin_id

        admin = User(
            email=ADMIN_EMAIL,
            password_hash=get_password_hash(ADMIN_PASSWORD),
            full_name=ADMIN_FULL_NAME,
            is_active=True,
            is_admin=True,
            email_verified=True,
        )
        db.add(admin)
        db.flush()

        db.add(
            UserProfile(
                user_id=admin.user_id,
                language="vi",
                timezone="Asia/Ho_Chi_Minh",
            )
        )

        db.commit()
        admin_id = admin.user_id
        print(f"CREATED admin account: {ADMIN_EMAIL}")
        return admin_id

    except Exception as exc:
        db.rollback()
        print(f"ERROR while seeding admin user: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("SEED ADMIN USER")
    print("=" * 60)
    admin_id = seed_admin_user()
    print("-" * 60)
    print(f"Email: {ADMIN_EMAIL}")
    print(f"Password: {ADMIN_PASSWORD}")
    print(f"User ID: {admin_id}")
    print("=" * 60)
