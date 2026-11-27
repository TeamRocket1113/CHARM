"""SQLAlchemy ORM models for CHARM.

Portfolio-scope note (spec §2): user profiles below include allergies,
medical conditions, and optional lab values, which are sensitive personal
data. This build implements no field-level encryption and no HIPAA/GDPR
controls — see README for what a production deployment would need to add.
"""
from __future__ import annotations

import enum
from datetime import date, datetime, timezone

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Sex(str, enum.Enum):
    male = "male"
    female = "female"


class ActivityLevel(str, enum.Enum):
    sedentary = "sedentary"
    light = "light"
    moderate = "moderate"
    active = "active"
    very_active = "very_active"


class Goal(str, enum.Enum):
    weight_loss = "weight_loss"
    muscle_gain = "muscle_gain"
    weight_gain = "weight_gain"
    maintenance = "maintenance"


class ExperienceLevel(str, enum.Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class RecipeSubmissionStatus(str, enum.Enum):
    pending = "pending"       # queued for validation (validation is actually synchronous,
                               # but the status is retained for API symmetry / future async use)
    valid = "valid"
    invalid = "invalid"
    folded_into_retrain = "folded_into_retrain"


class User(Base):
    """An account. Auth identity only — health data lives in HealthProfile."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    profile: Mapped["HealthProfile | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    recipe_submissions: Mapped[list["RecipeSubmission"]] = relationship(
        back_populates="submitted_by", cascade="all, delete-orphan"
    )


class HealthProfile(Base):
    """Sensitive per-user health/goal data driving plan generation.

    Every field here can influence a clinical-adjacent suggestion, so the
    §1 disclaimer must accompany any endpoint that reads this table.
    """

    __tablename__ = "health_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)

    sex: Mapped[Sex] = mapped_column(Enum(Sex), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    height_cm: Mapped[float] = mapped_column(Float, nullable=False)
    weight_kg: Mapped[float] = mapped_column(Float, nullable=False)
    activity_level: Mapped[ActivityLevel] = mapped_column(Enum(ActivityLevel), nullable=False)
    goal: Mapped[Goal] = mapped_column(Enum(Goal), nullable=False)
    experience_level: Mapped[ExperienceLevel] = mapped_column(
        Enum(ExperienceLevel), default=ExperienceLevel.beginner, nullable=False
    )

    # Free-form but validated against controlled vocab at the API layer.
    allergies: Mapped[list] = mapped_column(JSON, default=list)  # e.g. ["Nuts", "Dairy"]
    medical_conditions: Mapped[list] = mapped_column(JSON, default=list)
    # e.g. ["diabetes", "thyroid", "iron_deficiency", "heart_health", "bp_management"]
    diet_type: Mapped[str | None] = mapped_column(String(50), nullable=True)  # e.g. "Vegetarian"
    is_gluten_free_required: Mapped[bool] = mapped_column(Boolean, default=False)
    is_lactose_free_required: Mapped[bool] = mapped_column(Boolean, default=False)
    # Soft preference — boosts scoring toward these cuisines but never
    # excludes others (unlike allergies/diet_type, which are hard filters).
    preferred_cuisines: Mapped[list] = mapped_column(JSON, default=list)

    # Optional lab values (spec §1) — never required, only refine scoring if present.
    lab_values: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )

    user: Mapped["User"] = relationship(back_populates="profile")


class Recipe(Base):
    """A recipe row — either curated (seeded from the source dataset) or
    user-submitted. `recipe_id` is the string business key (e.g. R001,
    U-3-00007) used throughout the API contract; `id` is only an internal PK.
    """

    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recipe_id: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    recipe_name: Mapped[str] = mapped_column(String(255), nullable=False)
    cuisine: Mapped[str | None] = mapped_column(String(100), nullable=True)
    food_type: Mapped[str] = mapped_column(String(50), nullable=False)  # Vegetarian/Non-Veg/Vegan
    meal_type: Mapped[str] = mapped_column(String(20), nullable=False)  # Breakfast/Lunch/Dinner/Snack
    ingredients: Mapped[str] = mapped_column(Text, nullable=False)
    allergens: Mapped[str] = mapped_column(String(255), default="None detected")
    is_gluten_free: Mapped[bool] = mapped_column(Boolean, default=False)
    is_lactose_free: Mapped[bool] = mapped_column(Boolean, default=False)
    preparation_time: Mapped[int] = mapped_column(Integer, nullable=False)
    preparation: Mapped[str] = mapped_column(Text, nullable=False)

    # --- Nutrients (16 features, matches §5 / §7 feature vector) ---
    calories: Mapped[int] = mapped_column(Integer, nullable=False)
    protein_g: Mapped[float] = mapped_column(Float, nullable=False)
    carbs_g: Mapped[float] = mapped_column(Float, nullable=False)
    fat_g: Mapped[float] = mapped_column(Float, nullable=False)
    fiber_g: Mapped[float] = mapped_column(Float, nullable=False)
    saturated_fat_g: Mapped[float] = mapped_column(Float, nullable=False)
    sugar_g: Mapped[float] = mapped_column(Float, nullable=False)
    glycemic_index: Mapped[int] = mapped_column(Integer, nullable=False)
    iron_mg: Mapped[float] = mapped_column(Float, nullable=False)
    calcium_mg: Mapped[float] = mapped_column(Float, nullable=False)
    vitamin_d_mcg: Mapped[float] = mapped_column(Float, nullable=False)
    selenium_mcg: Mapped[float] = mapped_column(Float, nullable=False)
    vitamin_b12_mcg: Mapped[float] = mapped_column(Float, nullable=False)
    vitamin_c_mg: Mapped[float] = mapped_column(Float, nullable=False)
    sodium_mg: Mapped[float] = mapped_column(Float, nullable=False)
    potassium_mg: Mapped[float] = mapped_column(Float, nullable=False)

    # --- Precomputed suitability labels (source of truth for curated rows;
    # for user-submitted recipes these are filled in by the trained model
    # at scoring time and NOT persisted as ground truth here). ---
    suitable_for_diabetes: Mapped[bool] = mapped_column(Boolean, default=False)
    suitable_for_thyroid: Mapped[bool] = mapped_column(Boolean, default=False)
    suitable_for_weight_loss: Mapped[bool] = mapped_column(Boolean, default=False)
    suitable_for_muscle_gain: Mapped[bool] = mapped_column(Boolean, default=False)
    suitable_for_iron_deficiency: Mapped[bool] = mapped_column(Boolean, default=False)
    recommended_for_weight_gain: Mapped[bool] = mapped_column(Boolean, default=False)
    recommended_for_heart_health: Mapped[bool] = mapped_column(Boolean, default=False)
    recommended_for_bp_management: Mapped[bool] = mapped_column(Boolean, default=False)
    is_low_sodium: Mapped[bool] = mapped_column(Boolean, default=False)

    is_curated: Mapped[bool] = mapped_column(Boolean, default=True)  # False for user submissions
    owner_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    is_shared: Mapped[bool] = mapped_column(Boolean, default=False)  # opt-in to retrain pool
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class RecipeSubmission(Base):
    """Tracks the lifecycle of a user-submitted recipe independent of the
    Recipe row itself, so a user can query submission status (spec §9)."""

    __tablename__ = "recipe_submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    recipe_id: Mapped[str | None] = mapped_column(String(20), nullable=True)  # set once validated
    status: Mapped[RecipeSubmissionStatus] = mapped_column(
        Enum(RecipeSubmissionStatus), default=RecipeSubmissionStatus.pending
    )
    validation_errors: Mapped[list | None] = mapped_column(JSON, nullable=True)
    opted_in_to_sharing: Mapped[bool] = mapped_column(Boolean, default=False)
    retrain_batch_id: Mapped[int | None] = mapped_column(
        ForeignKey("retrain_batches.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    submitted_by: Mapped["User"] = relationship(back_populates="recipe_submissions")


class RetrainBatch(Base):
    """One background retraining run over a batch of opted-in submissions."""

    __tablename__ = "retrain_batches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    triggered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    recipe_count: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="running")  # running|succeeded|rolled_back
    checkpoint_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    held_out_metrics: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class MealPlan(Base):
    """A generated 7-day meal plan snapshot for a user, stored so the UI can
    reload it without recomputation and so scoring explanations persist."""

    __tablename__ = "meal_plans"
    __table_args__ = (UniqueConstraint("user_id", "week_start_date", name="uq_user_week"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    week_start_date: Mapped[date] = mapped_column(Date, nullable=False)
    daily_targets: Mapped[dict] = mapped_column(JSON, nullable=False)  # calories/macros used
    days: Mapped[dict] = mapped_column(JSON, nullable=False)  # {day: {slot: {recipe_id, score_breakdown}}}
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class WorkoutPlan(Base):
    """A generated 6-day workout plan snapshot for a user."""

    __tablename__ = "workout_plans"
    __table_args__ = (UniqueConstraint("user_id", "week_start_date", name="uq_user_week_workout"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    week_start_date: Mapped[date] = mapped_column(Date, nullable=False)
    goal: Mapped[str] = mapped_column(String(50), nullable=False)
    experience_level: Mapped[str] = mapped_column(String(50), nullable=False)
    days: Mapped[dict] = mapped_column(JSON, nullable=False)  # {day: {name, exercises: [...]}}
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
