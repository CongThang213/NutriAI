# Test Accounts (2026-03-16)

## Base URL
- Backend: http://localhost:8000

## User Accounts
- Email: test1@nutriai.com
- Password: Test123!
- Role: user

- Email: test2@nutriai.com
- Password: Test123!
- Role: user

- Email: test3@nutriai.com
- Password: Test123!
- Role: user

- Email: test4@nutriai.com
- Password: Test123!
- Role: user

## Admin Account
- Email: admin@nutriai.com
- Password: Admin123!
- Role: admin (is_admin=true)
- Verified: can access GET /admin/users

## Verification status
- Login check for all 5 accounts: OK (HTTP 200)
- Admin endpoint check (/admin/users): OK (HTTP 200)

## Notes
- Seeding scripts used:
  - backend/scripts/seed_test_users.py
  - backend/scripts/seed_admin_user.py
- Services started for seeding/testing:
  - postgres
  - redis
  - backend