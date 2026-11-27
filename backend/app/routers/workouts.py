"""Workout plan generation and retrieval."""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import ExperienceLevel, Goal, User, WorkoutPlan
from app.schemas.schemas import WorkoutDay, WorkoutPlanOut
from app.services.workout import generate_weekly_workout_plan

router = APIRouter(prefix="/plans/workouts", tags=["workout-plans"])


def _week_start(today: date | None = None) -> date:
    today = today or date.today()
    return today - timedelta(days=today.weekday())


@router.post("/generate", response_model=WorkoutPlanOut)
def generate_workout_plan(
    experience_level: ExperienceLevel | None = None,
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
) -> dict:
    """Generate (or regenerate) this week's 6-day workout split. Uses the
    profile's saved experience level unless an override is passed."""
    if user.profile is None:
        raise HTTPException(status_code=400, detail="Set up a health profile before generating a plan.")

    level = experience_level or user.profile.experience_level
    goal: Goal = user.profile.goal
    days = generate_weekly_workout_plan(goal, level)
    week_start = _week_start()

    serialized = {name: d.model_dump(mode="json") for name, d in days.items()}
    existing = (
        db.query(WorkoutPlan)
        .filter(WorkoutPlan.user_id == user.id, WorkoutPlan.week_start_date == week_start)
        .first()
    )
    if existing:
        existing.goal, existing.experience_level, existing.days = goal.value, level.value, serialized
    else:
        db.add(WorkoutPlan(
            user_id=user.id, week_start_date=week_start,
            goal=goal.value, experience_level=level.value, days=serialized,
        ))
    db.commit()

    return {"week_start_date": week_start, "goal": goal.value, "experience_level": level.value, "days": days}


@router.get("/current", response_model=WorkoutPlanOut)
def get_current_workout_plan(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> dict:
    """Fetch this week's stored workout plan, generating one if none exists."""
    week_start = _week_start()
    existing = (
        db.query(WorkoutPlan)
        .filter(WorkoutPlan.user_id == user.id, WorkoutPlan.week_start_date == week_start)
        .first()
    )
    if not existing:
        return generate_workout_plan(user=user, db=db)

    return {
        "week_start_date": existing.week_start_date,
        "goal": existing.goal,
        "experience_level": existing.experience_level,
        "days": {name: WorkoutDay(**d) for name, d in existing.days.items()},
    }
