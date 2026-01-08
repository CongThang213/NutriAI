# 🥗 NutriAI Backend - Complete API Documentation

> **Intelligent Nutrition Tracking System with AI-Powered Meal Planning**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)](https://www.postgresql.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Quick Start](#-quick-start)
- [API Endpoints](#-api-endpoints)
- [Database Schema](#-database-schema)
- [Authentication](#-authentication)
- [Deployment](#-deployment)
- [Contributing](#-contributing)

---

## ✨ Features

### Core Features ✅
- 🔐 **JWT Authentication** - Secure user authentication with refresh tokens
- 👤 **User Management** - Profile, goals, and preferences
- 🍽️ **Food Database** - 300+ Vietnamese foods with barcode support
- 📊 **Nutrition Tracking** - Meal logging with snapshot pattern
- ⚖️ **Weight Tracking** - Daily weight logs with progress analysis
- 📈 **Analytics** - Comprehensive nutrition insights and trends
- 🥘 **Recipe System** - Recipe management with auto-calculated nutrition
- 🗓️ **Meal Planning** - AI-like meal plan generation from recipes
- 🛒 **Shopping Lists** - Auto-generated from meal plans

### Advanced Features 🚀
- 📉 **Goal Tracking** - BMR/TDEE calculations with progress monitoring
- 🔍 **Smart Search** - Full-text search for foods and recipes
- ⭐ **Favorites** - Bookmark recipes
- 🎯 **Recommendations** - Personalized recipe suggestions
- 📊 **Macro Analysis** - Detailed protein/carbs/fat breakdown
- 🔄 **Flexible Meal Plans** - Regenerate specific days

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|------------|
| **Framework** | FastAPI 0.104+ |
| **Language** | Python 3.11+ |
| **Database** | PostgreSQL 15+ |
| **ORM** | SQLAlchemy 2.0 |
| **Validation** | Pydantic v2 |
| **Auth** | JWT (python-jose) |
| **Password** | Bcrypt |
| **Cache** | Redis (optional) |
| **Migration** | Alembic |
| **API Docs** | Swagger/OpenAPI |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis (optional, for caching)

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/nutriai-backend.git
cd nutriai-backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables
```bash
cp .env.example .env
# Edit .env with your configurations
```

**Required Environment Variables:**
```env
DATABASE_URL=postgresql://user:password@localhost:5432/nutriai_db
JWT_SECRET_KEY=your-super-secret-key-change-this
CORS_ORIGINS=http://localhost:3000
```

### 5. Run Database Migrations
```bash
alembic upgrade head
```

### 6. (Optional) Seed Database
```bash
python scripts/seed_foods.py
python scripts/seed_recipes.py
```

### 7. Start Development Server
```bash
uvicorn app.main:app --reload --port 8000
```

### 8. Access API Documentation
```
http://localhost:8000/docs  (Swagger UI)
http://localhost:8000/redoc (ReDoc)
```

---

## 🐳 Docker Deployment

### Development
```bash
docker-compose up -d
```

### Production
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### With Optional Services
```bash
# With Celery worker
docker-compose --profile celery up -d

# With AI services (Qdrant)
docker-compose --profile ai up -d

# With pgAdmin
docker-compose --profile tools up -d
```

---

## 📚 API Endpoints

### 🔐 Authentication (5 endpoints)
```
POST   /auth/register       - Register new user
POST   /auth/login          - Login with JWT
POST   /auth/refresh        - Refresh access token
GET    /auth/me             - Get current user
POST   /auth/logout         - Logout
```

### 👤 User Profile (2 endpoints)
```
GET    /users/me/profile    - Get profile with BMI
PATCH  /users/me/profile    - Update profile
```

### 🎯 User Goals (4 endpoints)
```
POST   /users/me/goals      - Create goal
GET    /users/me/goals      - List all goals
GET    /users/me/goals/active - Get active goal
PATCH  /users/me/goals/{id} - Update goal
```

### 🍽️ Foods (6 endpoints)
```
GET    /foods               - List foods with filters
GET    /foods/search        - Search by name
GET    /foods/categories    - Get all categories
GET    /foods/barcode/{code} - Barcode lookup
GET    /foods/{id}          - Food detail with servings
POST   /foods               - Create food (admin)
```

### 📊 Food Logging (7 endpoints)
```
POST   /food-logs           - Log meal
GET    /food-logs           - Get logs by date
GET    /food-logs/summary   - Daily nutrition summary
DELETE /food-logs/{id}      - Delete log

POST   /food-logs/weight    - Log weight
GET    /food-logs/weight    - Weight history
GET    /food-logs/weight/latest - Latest weight
```

### 📈 Analytics (8 endpoints)
```
GET /analytics/nutrition-trends     - Daily/weekly/monthly trends
GET /analytics/weight-progress      - Weight tracking with trends
GET /analytics/macro-distribution   - Protein/carbs/fat breakdown
GET /analytics/calorie-comparison   - Target vs actual
GET /analytics/meal-patterns        - Which meals user logs most
GET /analytics/goal-progress        - Progress towards goal
GET /analytics/food-frequency       - Most logged foods
GET /analytics/weekly-summary       - Comprehensive report
```

### 🥘 Recipes (14 endpoints)
```
POST   /recipes                    - Create recipe
GET    /recipes                    - List with filters
GET    /recipes/search             - Search by name
GET    /recipes/categories         - All categories
GET    /recipes/popular            - Popular recipes
GET    /recipes/recommendations    - Personalized
GET    /recipes/{id}               - Recipe detail
PATCH  /recipes/{id}               - Update (creator)
DELETE /recipes/{id}               - Delete (creator)

POST   /recipes/{id}/favorite      - Add to favorites
DELETE /recipes/{id}/favorite      - Remove favorite
GET    /recipes/favorites/my       - My favorites

PATCH  /recipes/{id}/verify        - Verify (admin)
```

### 🗓️ Meal Planning (9 endpoints)
```
POST   /meal-plans/generate         - AI-like generation
GET    /meal-plans/{id}/shopping-list - Generate shopping list
GET    /meal-plans/{id}/analysis    - Nutrition analysis
POST   /meal-plans/{id}/regenerate-day - Regenerate specific day

POST   /meal-plans                  - Create manually
POST   /meal-plans/{id}/items       - Add item manually
GET    /meal-plans                  - List plans
GET    /meal-plans/{id}             - Plan detail
DELETE /meal-plans/{id}             - Delete plan
```

### 🔧 Admin (4 endpoints)
```
GET    /admin/users          - List all users
GET    /admin/stats          - Dashboard stats
PATCH  /admin/users/{id}/status - Update user status
PATCH  /recipes/{id}/verify   - Verify recipe
```

**TOTAL: 59 ENDPOINTS** ✅

---

## 🗄️ Database Schema

### Tables (12)
```
✅ users               - User accounts
✅ user_profiles       - Extended profile info
✅ user_goals          - Nutrition goals
✅ foods               - Master food database
✅ food_servings       - Serving sizes
✅ food_logs           - Meal diary (snapshot pattern)
✅ weight_logs         - Weight tracking
✅ recipes             - Recipe database
✅ recipe_ingredients  - Recipe components
✅ recipe_favorites    - User bookmarks
✅ meal_plans          - Meal plans
✅ meal_plan_items     - Individual meals
```

### Key Design Patterns
- **UUID Primary Keys** - For all tables
- **Decimal Precision** - For nutrition values
- **Snapshot Pattern** - Food logs preserve nutrition at log time
- **Soft Delete** - Users, goals, meal plans, recipes
- **Composite Indexes** - For query optimization
- **Check Constraints** - Data validation at DB level

---

## 🔐 Authentication

### JWT Token Flow
```
1. User registers → Password hashed with bcrypt
2. User logs in → Receives access token (15 min) + refresh token (7 days)
3. Client includes access token in requests: Authorization: Bearer {token}
4. Token expires → Use refresh token to get new access token
```

### Protected Routes
All endpoints except `/auth/register` and `/auth/login` require authentication.

**Example:**
```bash
# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "Password123"}'

# Response
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 900
}

# Use token
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

---

## 📊 Usage Examples

### 1. Register & Login
```bash
# Register
POST /auth/register
{
  "email": "user@example.com",
  "password": "SecurePass123",
  "full_name": "John Doe"
}

# Login
POST /auth/login
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

### 2. Set Up Profile & Goal
```bash
# Update profile
PATCH /users/me/profile
{
  "date_of_birth": "1990-01-01",
  "gender": "male",
  "height_cm": 175,
  "activity_level": "moderately_active"
}

# Create goal
POST /users/me/goals
{
  "goal_type": "weight_loss",
  "current_weight_kg": 80,
  "target_weight_kg": 75,
  "target_date": "2024-06-01"
}
```

### 3. Log Food
```bash
# Search for food
GET /foods/search?q=cơm

# Log meal
POST /food-logs
{
  "food_id": "uuid-of-rice",
  "serving_id": "uuid-of-serving",
  "meal_type": "lunch",
  "meal_date": "2024-01-15",
  "quantity": 1.5
}

# Get daily summary
GET /food-logs/summary?meal_date=2024-01-15
```

### 4. Generate Meal Plan
```bash
# Generate 7-day plan
POST /meal-plans/generate?plan_name=My Week&days=7&tags=healthy,quick

# Get shopping list
GET /meal-plans/{plan_id}/shopping-list

# Analyze plan
GET /meal-plans/{plan_id}/analysis
```

---

## 🧪 Testing

```bash
# Install test dependencies
pip install pytest pytest-cov pytest-asyncio

# Run tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py
```

---

## 📦 Project Structure

```
nutriai-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app
│   ├── config.py               # Settings
│   ├── database.py             # DB connection
│   │
│   ├── models/                 # SQLAlchemy models (12 tables)
│   │   ├── base.py
│   │   ├── user.py
│   │   ├── food.py
│   │   ├── food_log.py
│   │   ├── recipe.py
│   │   └── meal_plan.py
│   │
│   ├── schemas/                # Pydantic schemas
│   │   ├── user.py
│   │   ├── food.py
│   │   ├── food_log.py
│   │   ├── recipe.py
│   │   └── meal_plan.py
│   │
│   ├── routes/                 # API routes (59 endpoints)
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── goal.py
│   │   ├── food.py
│   │   ├── food_log.py
│   │   ├── analytics.py
│   │   ├── recipe.py
│   │   ├── meal_plan.py
│   │   └── admin.py
│   │
│   ├── services/               # Business logic
│   │   ├── auth_service.py
│   │   ├── user_service.py
│   │   ├── goal_service.py
│   │   ├── food_service.py
│   │   ├── food_log_service.py
│   │   ├── analytics_service.py
│   │   ├── recipe_service.py
│   │   ├── meal_plan_service.py
│   │   └── meal_plan_generator.py
│   │
│   └── utils/
│       ├── security.py         # JWT + bcrypt
│       └── dependencies.py     # Auth dependencies
│
├── alembic/                    # Database migrations
│   ├── versions/
│   └── env.py
│
├── tests/                      # Test suite
│   ├── test_auth.py
│   ├── test_food_log.py
│   └── ...
│
├── scripts/                    # Utility scripts
│   ├── seed_foods.py
│   └── seed_recipes.py
│
├── .env.example
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 🔧 Configuration

### Environment Variables
```env
# App
APP_NAME=NutriAI
APP_VERSION=1.0.0
ENVIRONMENT=production
DEBUG=False

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/nutriai_db

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
JWT_SECRET_KEY=your-256-bit-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Security
BCRYPT_ROUNDS=12

# CORS
CORS_ORIGINS=https://nutriai.com,https://admin.nutriai.com
```

---

## 🚀 Deployment

### Production Checklist
- [ ] Change `JWT_SECRET_KEY` to strong random value
- [ ] Set `DEBUG=False`
- [ ] Configure production database
- [ ] Setup SSL/HTTPS
- [ ] Configure CORS properly
- [ ] Setup monitoring (Sentry)
- [ ] Configure file storage (S3/CloudFlare)
- [ ] Setup backups
- [ ] Configure rate limiting
- [ ] Setup CI/CD pipeline

### Recommended Platforms
- **Backend**: Railway, Render, DigitalOcean
- **Database**: Supabase, Railway, AWS RDS
- **Redis**: Upstash, Redis Cloud
- **File Storage**: AWS S3, CloudFlare R2

---

## 📝 License

MIT License - See [LICENSE](LICENSE) file

---

## 👥 Contributors

- **Backend Lead** - [Your Name]
- **Database Design** - [Team Member]
- **API Development** - [Team Member]

---

## 📞 Support

- **Documentation**: http://localhost:8000/docs
- **Issues**: [GitHub Issues](https://github.com/yourusername/nutriai-backend/issues)
- **Email**: support@nutriai.com

---

**Built with ❤️ using FastAPI**