<div align="center">

# 🍀 CHARM

### Care, Health & AI-based Regimen Manager

**Personalized weekly meal and workout plans, built from your health profile and ranked by an explainable scoring engine backed by a PyTorch suitability model.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.5-EE4C2C?logo=pytorch&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16%2B-4169E1?logo=postgresql&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind-v4-06B6D4?logo=tailwindcss&logoColor=white)

<img src="docs/landing.jpg" alt="CHARM landing page" width="820" />

</div>

> [!IMPORTANT]
> **CHARM is not a medical device.** It is a wellness and informational tool. Its recommendations are not medical advice. Consult a qualified healthcare professional before changing your diet or exercise routine.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [How It Works](#how-it-works)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [API Reference](#api-reference)
- [Machine Learning Model](#machine-learning-model)
- [Deployment](#deployment)
- [Known Limitations](#known-limitations)

---

## Overview

Generic diet charts and calorie counters ignore the things that matter most: a person's goals, health conditions, allergies, food preferences, and training experience. CHARM takes a user's health profile and generates:

- a **7-day meal plan** whose recipes are ranked by calorie fit, macro fit, health suitability and variety, and
- a **6-day workout split** (push / pull / legs ×2) scaled to the user's goal and experience level.

Every ranking decision breaks down into named, weighted components, so users can see *why* a recipe was chosen instead of trusting a black box.

## Features

| | |
|---|---|
| 🔐 **Authentication** | JWT-based sign-up and login with bcrypt password hashing |
| 🧬 **Health profile** | Age, sex, height, weight, activity level, goal, medical conditions, allergies, food type and cuisine preferences |
| 🔥 **Nutrition targets** | BMR via the Mifflin–St Jeor equation, TDEE via standard activity multipliers, and goal-specific macro targets |
| 🥗 **Weekly meal plans** | Breakfast, lunch, dinner and snack slots filled from a 300-recipe dataset, with an explainable per-recipe score breakdown |
| 🏋️ **Workout plans** | Rule-based 6-day PPL split with sets, rep ranges and intensity tuned to goal and experience |
| 🤖 **AI health suitability** | A multi-label PyTorch classifier rates each recipe against conditions such as diabetes, thyroid, heart health, BP and iron deficiency |
| 📝 **Recipe submissions** | Users submit their own recipes, with field-level validation (plausible ranges and macro/calorie consistency) |
| 🔁 **Continuous learning** | Opted-in submissions trigger background retraining, with a regression guard and rollback checkpoint |
| 🌗 **Modern UI** | Responsive glass-style dashboard with light and dark themes |

## How It Works

```
┌──────────────┐     ┌─────────────────────┐     ┌──────────────────────────────┐
│ Health       │ ──► │ Nutrition service   │ ──► │ Daily kcal + macro targets   │
│ profile      │     │ (Mifflin–St Jeor,   │     │ split across meal slots      │
└──────────────┘     │  TDEE, goal macros) │     └──────────────┬───────────────┘
                     └─────────────────────┘                    │
                                                                ▼
┌──────────────┐     ┌─────────────────────┐     ┌──────────────────────────────┐
│ Recipe DB    │ ──► │ Hard filters        │ ──► │ Weighted scoring engine      │
│ (PostgreSQL) │     │ allergens, food     │     │  30% calorie fit             │
└──────────────┘     │ type, meal type     │     │  25% macro fit               │
                     └─────────────────────┘     │  35% health suitability (ML) │
                                                 │  10% variety                 │
                                                 └──────────────┬───────────────┘
                                                                ▼
                                                     7-day meal plan with an
                                                     auditable score breakdown
```

**Health suitability** is the average of the classifier's probabilities for every label that applies to the user: one for their goal plus one per medical condition. A user managing diabetes who wants to lose weight therefore blends `suitable_for_diabetes` and `suitable_for_weight_loss`.

## Tech Stack

**Backend:** FastAPI · SQLAlchemy 2 · Alembic · PostgreSQL · Pydantic v2 · python-jose (JWT) · passlib/bcrypt · PyTorch · scikit-learn · pandas

**Frontend:** React 19 · TypeScript · Vite 8 · Tailwind CSS v4 · React Router 7

**Infrastructure:** Docker · AWS ECS Fargate / App Runner · Amazon RDS for PostgreSQL · Vercel

## Project Structure

```
charm/
├── backend/
│   ├── alembic/                  # Database migrations
│   ├── app/
│   │   ├── core/                 # Settings, DB session, security, dependencies
│   │   ├── data/                 # recipes.xlsx source dataset (300 recipes)
│   │   ├── ml/                   # Model architecture, inference, trained checkpoint
│   │   ├── ml_training/          # Training script + background retrain scheduler
│   │   ├── models/               # SQLAlchemy ORM models
│   │   ├── routers/              # auth, profile, meal plans, workouts, recipes
│   │   ├── schemas/              # Pydantic request/response schemas
│   │   ├── scripts/              # Dataset export + database seeding
│   │   ├── services/             # Nutrition, scoring, workout, recipe validation
│   │   └── main.py               # FastAPI entry point
│   ├── Dockerfile
│   ├── requirements.txt
│   └── start.sh                  # Runs migrations, then starts Uvicorn
├── frontend/
│   ├── public/                   # Static assets
│   └── src/
│       ├── components/           # Dashboard, plan views, forms, UI primitives
│       ├── context/              # Auth and theme providers
│       ├── hooks/                # Data-fetching hooks
│       ├── lib/                  # API client and helpers
│       └── pages/                # Landing, login, profile, overview, plans, recipes
├── docs/                         # README assets
└── .env.example                  # Environment variable template
```

## Getting Started

### Prerequisites

- **Python** 3.11+
- **Node.js** 20+ and npm
- **PostgreSQL** 16+ (local install or Docker)

### 1. Clone the repository

```bash
git clone https://github.com/TeamRocket1113/CHARM.git
cd CHARM
```

### 2. Start PostgreSQL

With Docker:

```bash
docker run -d --name charm-db \
  -e POSTGRES_USER=charm -e POSTGRES_PASSWORD=charm -e POSTGRES_DB=charm \
  -p 5432:5432 postgres:16
```

Or, with an existing PostgreSQL install, create the database (`CREATE DATABASE charm;`) and point `DATABASE_URL` at your own credentials.

### 3. Set up the backend

```bash
cd backend
python -m venv venv

# macOS / Linux
source venv/bin/activate
# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
cp ../.env.example .env        # then edit DATABASE_URL and JWT_SECRET_KEY
```

Create the schema and load the recipe dataset:

```bash
alembic upgrade head                 # must run before seeding
python -m app.scripts.export_dataset # recipes.xlsx -> recipes.json
python -m app.scripts.seed_recipes   # recipes.json -> PostgreSQL
```

Start the API:

```bash
uvicorn app.main:app --reload
```

The API runs at **http://localhost:8000**, with interactive docs at **http://localhost:8000/docs**.

### 4. Set up the frontend

```bash
cd ../frontend
npm install
cp ../.env.example .env        # only VITE_API_URL is read by the frontend
npm run dev
```

The app runs at **http://localhost:5173**.

> [!TIP]
> If port 5173 is already in use, Vite picks another port. Add that origin to `CORS_ORIGINS` in `backend/.env`, or the browser will block API requests.

## Configuration

All configuration comes from environment variables (or a `.env` file). See [`.env.example`](.env.example).

| Variable | Description | Default |
|---|---|---|
| `ENVIRONMENT` | `development`, `staging` or `production` | `development` |
| `DATABASE_URL` | PostgreSQL DSN. Percent-encode special characters in the password. Append `?sslmode=require` on RDS. | `postgresql://charm:charm@localhost:5432/charm` |
| `JWT_SECRET_KEY` | Secret used to sign access tokens. Generate one with `openssl rand -hex 32`. | — |
| `JWT_ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime in minutes | `10080` (7 days) |
| `CORS_ORIGINS` | Comma-separated list of allowed frontend origins, with no trailing slash | `http://localhost:5173` |
| `RETRAIN_BATCH_THRESHOLD` | Number of opted-in recipe submissions that triggers a retrain | `10` |
| `VITE_API_URL` | *(Frontend, build-time)* Backend base URL | `http://localhost:8000` |

> [!WARNING]
> Never commit real `.env` files. They are already excluded by `.gitignore`.

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/auth/signup` | Register a new user |
| `POST` | `/auth/login` | Get a JWT access token |
| `GET` | `/profile` | Get the current user's health profile |
| `PUT` | `/profile` | Create or update the health profile |
| `POST` | `/plans/meals/generate` | Generate a new 7-day meal plan |
| `GET` | `/plans/meals/current` | Get the latest meal plan |
| `POST` | `/plans/workouts/generate` | Generate a new 6-day workout plan |
| `GET` | `/plans/workouts/current` | Get the latest workout plan |
| `GET` | `/recipes` | List recipes |
| `POST` | `/recipes` | Submit a recipe for validation |
| `GET` | `/recipes/submissions` | List your recipe submissions |
| `GET` | `/recipes/submissions/{id}` | Get the status of one submission |
| `GET` | `/health` | Liveness probe |

The full interactive schema is available at `/docs` (Swagger UI) while the server is running.

## Machine Learning Model

The health-suitability component is a small multi-label neural network. It is kept deliberately compact because the dataset has about 300 rows, and a deep network would overfit.

- **Input:** 16 nutrient features: calories, protein, carbs, fat, fiber, saturated fat, sugar, glycemic index, iron, calcium, vitamin D, selenium, vitamin B12, vitamin C, sodium and potassium
- **Architecture:** `16 → 32 → 16 → 9`, with ReLU activations and 0.3 dropout
- **Output:** 9 independent sigmoid probabilities: diabetes, thyroid, weight loss, muscle gain, iron deficiency, weight gain, heart health, BP management and low sodium

A trained checkpoint ships at `backend/app/ml/suitability_model.pt`, so the app works out of the box. To retrain manually:

```bash
cd backend
python -m app.ml_training.train_suitability_model
```

**Automatic retraining** runs in the background once `RETRAIN_BATCH_THRESHOLD` users have opted in to sharing their submitted recipes. A new checkpoint replaces the live one only if held-out macro-F1 doesn't drop beyond a small tolerance. The previous checkpoint is always kept for rollback (see `app/ml_training/retrain_scheduler.py`).

## Deployment

### Backend → AWS

1. Build the image: `docker build -t charm-backend backend/`
2. Push it to Amazon ECR and run it on **ECS Fargate** or **App Runner**. The container reads all configuration from environment variables.
3. Use **Amazon RDS for PostgreSQL** and set `DATABASE_URL` with `?sslmode=require`.
4. Store `DATABASE_URL` and `JWT_SECRET_KEY` in **AWS Secrets Manager**, not in the image.
5. Set `CORS_ORIGINS` to your Vercel domain(s).
6. `start.sh` runs `alembic upgrade head` before booting Uvicorn, so migrations apply automatically on each deploy.

### Frontend → Vercel

1. Import the `frontend/` directory as a Vercel project with the **Vite** framework preset.
2. Set the build-time environment variable `VITE_API_URL` to your deployed backend URL.
3. Vercel serves the static `vite build` output. There is no server-side rendering.

## Known Limitations

- **Data privacy is portfolio-scope.** There is no field-level encryption and no HIPAA/GDPR controls, so don't store real medical data in a deployment.
- **The weight-loss signal is weaker than the others.** The `suitable_for_weight_loss` label is under-represented in the source dataset. This is documented rather than compensated for with class weighting.
- **No automated tests or CI** are included yet.

---

<div align="center">

Built with ❤️ by **Team Rocket**

</div>
