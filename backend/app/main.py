"""CHARM FastAPI application entrypoint."""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routers import auth, plans, profile, recipes, workouts
from app.schemas.schemas import MEDICAL_DISCLAIMER

logging.basicConfig(level=logging.INFO)
settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Care, Health & AI-based Regimen Manager API. "
        f"Disclaimer: {MEDICAL_DISCLAIMER}"
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(plans.router)
app.include_router(workouts.router)
app.include_router(recipes.router)


@app.get("/health")
def health_check() -> dict:
    """Liveness probe for the container orchestrator."""
    return {"status": "ok"}


@app.get("/")
def root() -> dict:
    return {"service": settings.APP_NAME, "disclaimer": MEDICAL_DISCLAIMER}
