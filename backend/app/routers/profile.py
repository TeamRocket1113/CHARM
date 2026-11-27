"""Health profile create/read/update. Every response includes the §1
medical disclaimer since this data drives clinically-adjacent suggestions.
"""
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import HealthProfile, MealPlan, User, WorkoutPlan
from app.schemas.schemas import HealthProfileIn, HealthProfileOut

router = APIRouter(prefix="/profile", tags=["profile"])


def _current_week_start(today: date | None = None) -> date:
    today = today or date.today()
    return today - timedelta(days=today.weekday())


def _invalidate_current_week_plans(db: Session, user_id: int) -> None:
    """Delete this week's stored meal/workout plans so the next fetch
    regenerates from the just-saved profile, instead of silently serving a
    plan built under the old diet/allergy/goal settings."""
    week_start = _current_week_start()
    db.query(MealPlan).filter(
        MealPlan.user_id == user_id, MealPlan.week_start_date == week_start
    ).delete()
    db.query(WorkoutPlan).filter(
        WorkoutPlan.user_id == user_id, WorkoutPlan.week_start_date == week_start
    ).delete()


@router.get("", response_model=HealthProfileOut)
def get_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> HealthProfile:
    if user.profile is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No health profile set up yet")
    return user.profile


@router.put("", response_model=HealthProfileOut)
def upsert_profile(
    payload: HealthProfileIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> HealthProfile:
    """Create or fully replace the caller's health profile. See
    schemas.MEDICAL_DISCLAIMER for the disclaimer text (spec §1) — the UI
    must display it alongside anything derived from this profile.

    Any change here (diet type, allergies, goal, etc.) invalidates this
    week's stored meal/workout plans so they regenerate on next view,
    rather than continuing to serve a plan built under the old profile.
    """
    if user.profile is None:
        profile = HealthProfile(user_id=user.id, **payload.model_dump())
        db.add(profile)
    else:
        for k, v in payload.model_dump().items():
            setattr(user.profile, k, v)
        profile = user.profile

    db.flush()
    _invalidate_current_week_plans(db, user.id)
    db.commit()
    db.refresh(profile)
    return profile