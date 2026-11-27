"""Meal plan generation and retrieval."""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import HealthProfile, MealPlan, Recipe, User
from app.schemas.schemas import DailyTargets, MealPlanOut, PlannedRecipe
from app.services.nutrition import compute_daily_targets
from app.services.scoring import build_weekly_meal_plan

router = APIRouter(prefix="/plans/meals", tags=["meal-plans"])


def _week_start(today: date | None = None) -> date:
    today = today or date.today()
    return today - timedelta(days=today.weekday())  # Monday of the current week


def _require_profile(user: User) -> HealthProfile:
    if user.profile is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Set up a health profile before generating a plan.",
        )
    return user.profile


@router.post("/generate", response_model=MealPlanOut)
def generate_meal_plan(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> dict:
    """Generate (or regenerate) this week's 7-day meal plan."""
    profile = _require_profile(user)
    all_recipes = db.query(Recipe).all()
    if not all_recipes:
        raise HTTPException(status_code=500, detail="No recipes are seeded yet.")

    daily_targets = compute_daily_targets(
        sex=profile.sex, weight_kg=profile.weight_kg, height_cm=profile.height_cm,
        dob=profile.date_of_birth, activity_level=profile.activity_level, goal=profile.goal,
    )
    week_start = _week_start()
    plan_data = build_weekly_meal_plan(all_recipes, profile, daily_targets, week_start)

    existing = (
        db.query(MealPlan)
        .filter(MealPlan.user_id == user.id, MealPlan.week_start_date == week_start)
        .first()
    )
    serialized_days = {
        day: {slot: pr.model_dump(mode="json") for slot, pr in slots.items()}
        for day, slots in plan_data["days"].items()
    }
    if existing:
        existing.daily_targets = daily_targets.model_dump(mode="json")
        existing.days = serialized_days
    else:
        db.add(MealPlan(
            user_id=user.id, week_start_date=week_start,
            daily_targets=daily_targets.model_dump(mode="json"), days=serialized_days,
        ))
    db.commit()

    return {
        "week_start_date": week_start,
        "daily_targets": daily_targets,
        "days": plan_data["days"],
    }


@router.get("/current", response_model=MealPlanOut)
def get_current_meal_plan(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> dict:
    """Fetch this week's stored plan, generating one if none exists yet."""
    week_start = _week_start()
    existing = (
        db.query(MealPlan)
        .filter(MealPlan.user_id == user.id, MealPlan.week_start_date == week_start)
        .first()
    )
    if not existing:
        return generate_meal_plan(user=user, db=db)

    return {
        "week_start_date": existing.week_start_date,
        "daily_targets": DailyTargets(**existing.daily_targets),
        "days": {
            day: {slot: PlannedRecipe(**pr) for slot, pr in slots.items()}
            for day, slots in existing.days.items()
        },
    }
