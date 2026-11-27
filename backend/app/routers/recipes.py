"""User recipe submission, status lookup, and the shared curated catalog
(spec §9)."""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.ml_training.retrain_scheduler import maybe_trigger_retrain
from app.models.models import Recipe, RecipeSubmission, RecipeSubmissionStatus, User
from app.schemas.schemas import RecipeOut, RecipeSubmissionIn, RecipeSubmissionStatusOut
from app.services.recipe_validation import ValidationError, validate_submission

router = APIRouter(prefix="/recipes", tags=["recipes"])


def _next_user_recipe_id(db: Session, user_id: int) -> str:
    """User-submitted IDs are scoped per-user to avoid collisions with
    curated R### IDs: U-{user_id}-{sequence}."""
    count = db.query(RecipeSubmission).filter(RecipeSubmission.user_id == user_id).count()
    return f"U-{user_id}-{count + 1:05d}"


@router.get("", response_model=list[RecipeOut])
def list_recipes(
    meal_type: str | None = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[Recipe]:
    """Browse the catalog: curated recipes plus the caller's own submissions."""
    query = db.query(Recipe).filter(
        (Recipe.is_curated.is_(True)) | (Recipe.owner_user_id == user.id)
    )
    if meal_type:
        query = query.filter(Recipe.meal_type == meal_type)
    return query.all()


@router.post("", response_model=RecipeSubmissionStatusOut, status_code=status.HTTP_201_CREATED)
def submit_recipe(
    payload: RecipeSubmissionIn, background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
) -> RecipeSubmission:
    """Submit a new recipe. Validation is synchronous (spec §9): a 422-style
    result with the specific field/reason is returned immediately below via
    the submission's `validation_errors`, not a bare rejection.

    On success the recipe is usable in the caller's own plans right away —
    the suitability model scores any nutrient vector, no retrain needed.
    Sharing into the shared retrain pool requires `opt_in_to_sharing=true`
    and is never assumed silently (spec §2, §9).
    """
    try:
        validate_submission(payload)
    except ValidationError as e:
        submission = RecipeSubmission(
            user_id=user.id, status=RecipeSubmissionStatus.invalid,
            validation_errors=e.errors, opted_in_to_sharing=payload.opt_in_to_sharing,
        )
        db.add(submission)
        db.commit()
        db.refresh(submission)
        raise HTTPException(status_code=422, detail=e.errors) from e

    recipe_id = _next_user_recipe_id(db, user.id)
    recipe = Recipe(
        recipe_id=recipe_id, is_curated=False, owner_user_id=user.id,
        is_shared=payload.opt_in_to_sharing,
        **payload.model_dump(exclude={"opt_in_to_sharing"}),
    )
    db.add(recipe)

    submission = RecipeSubmission(
        user_id=user.id, recipe_id=recipe_id, status=RecipeSubmissionStatus.valid,
        opted_in_to_sharing=payload.opt_in_to_sharing,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    if payload.opt_in_to_sharing:
        background_tasks.add_task(maybe_trigger_retrain, db)

    return submission


@router.get("/submissions/{submission_id}", response_model=RecipeSubmissionStatusOut)
def get_submission_status(
    submission_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> RecipeSubmission:
    """Check whether a submission is pending/valid/invalid and whether it's
    been folded into a shared-model retrain (spec §9)."""
    submission = db.get(RecipeSubmission, submission_id)
    if not submission or submission.user_id != user.id:
        raise HTTPException(status_code=404, detail="Submission not found")
    return submission


@router.get("/submissions", response_model=list[RecipeSubmissionStatusOut])
def list_my_submissions(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[RecipeSubmission]:
    return (
        db.query(RecipeSubmission)
        .filter(RecipeSubmission.user_id == user.id)
        .order_by(RecipeSubmission.created_at.desc())
        .all()
    )
