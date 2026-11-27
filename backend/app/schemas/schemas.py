"""Pydantic request/response schemas for the CHARM API."""
from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

# Text shown wherever a plan is generated or displayed — see spec §1.
MEDICAL_DISCLAIMER = (
    "CHARM provides general nutrition information and is not a substitute for "
    "advice from a licensed physician or registered dietitian. Do not use this "
    "to manage a diagnosed medical condition without clinician oversight."
)

ALLOWED_ALLERGENS = {
    "None detected", "Fish", "Dairy", "Shellfish", "Gluten", "Nuts", "Egg", "Soy",
}
ALLOWED_FOOD_TYPES = {"Vegetarian", "Non-Vegetarian", "Vegan"}
ALLOWED_MEAL_TYPES = {"Breakfast", "Lunch", "Dinner", "Snack"}
ALLOWED_CONDITIONS = {
    "diabetes", "thyroid", "iron_deficiency", "heart_health", "bp_management",
}


# ---------- Auth ----------

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class UserRead(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


# ---------- Health profile ----------

class HealthProfileIn(BaseModel):
    sex: Literal["male", "female"]
    date_of_birth: date
    height_cm: float = Field(gt=0, lt=272)
    weight_kg: float = Field(gt=0, lt=650)
    activity_level: Literal["sedentary", "light", "moderate", "active", "very_active"]
    goal: Literal["weight_loss", "muscle_gain", "weight_gain", "maintenance"]
    experience_level: Literal["beginner", "intermediate", "advanced"] = "beginner"
    allergies: list[str] = Field(default_factory=list)
    medical_conditions: list[str] = Field(default_factory=list)
    diet_type: str | None = None
    is_gluten_free_required: bool = False
    is_lactose_free_required: bool = False
    preferred_cuisines: list[str] = Field(default_factory=list)
    lab_values: dict[str, float] | None = None

    @field_validator("medical_conditions")
    @classmethod
    def _validate_conditions(cls, v: list[str]) -> list[str]:
        unknown = set(v) - ALLOWED_CONDITIONS
        if unknown:
            raise ValueError(f"Unknown medical_conditions: {sorted(unknown)}")
        return v


class HealthProfileOut(HealthProfileIn):
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True


# ---------- Recipes ----------

class RecipeOut(BaseModel):
    recipe_id: str
    recipe_name: str
    cuisine: str | None
    food_type: str
    meal_type: str
    ingredients: str
    allergens: str
    is_gluten_free: bool
    is_lactose_free: bool
    preparation_time: int
    preparation: str
    calories: int
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    saturated_fat_g: float
    sugar_g: float
    glycemic_index: int
    iron_mg: float
    calcium_mg: float
    vitamin_d_mcg: float
    selenium_mcg: float
    vitamin_b12_mcg: float
    vitamin_c_mg: float
    sodium_mg: float
    potassium_mg: float
    is_curated: bool

    class Config:
        from_attributes = True


class RecipeSubmissionIn(BaseModel):
    recipe_name: str
    cuisine: str | None = None
    food_type: str
    meal_type: str
    ingredients: str
    allergens: str = "None detected"
    is_gluten_free: bool
    is_lactose_free: bool
    preparation_time: int = Field(gt=0, le=300)
    preparation: str
    calories: int = Field(gt=0, le=3000)
    protein_g: float = Field(ge=0, le=300)
    carbs_g: float = Field(ge=0, le=400)
    fat_g: float = Field(ge=0, le=250)
    fiber_g: float = Field(ge=0, le=100)
    saturated_fat_g: float = Field(ge=0, le=150)
    sugar_g: float = Field(ge=0, le=200)
    glycemic_index: int = Field(ge=0, le=110)
    iron_mg: float = Field(ge=0, le=60)
    calcium_mg: float = Field(ge=0, le=3000)
    vitamin_d_mcg: float = Field(ge=0, le=250)
    selenium_mcg: float = Field(ge=0, le=500)
    vitamin_b12_mcg: float = Field(ge=0, le=100)
    vitamin_c_mg: float = Field(ge=0, le=2000)
    sodium_mg: float = Field(ge=0, le=6000)
    potassium_mg: float = Field(ge=0, le=6000)
    opt_in_to_sharing: bool = False

    @field_validator("food_type")
    @classmethod
    def _food_type(cls, v: str) -> str:
        if v not in ALLOWED_FOOD_TYPES:
            raise ValueError(f"food_type must be one of {sorted(ALLOWED_FOOD_TYPES)}")
        return v

    @field_validator("meal_type")
    @classmethod
    def _meal_type(cls, v: str) -> str:
        if v not in ALLOWED_MEAL_TYPES:
            raise ValueError(f"meal_type must be one of {sorted(ALLOWED_MEAL_TYPES)}")
        return v


class RecipeSubmissionStatusOut(BaseModel):
    id: int
    recipe_id: str | None
    status: str
    validation_errors: list[dict[str, str]] | None
    opted_in_to_sharing: bool
    retrain_batch_id: int | None
    created_at: datetime

    class Config:
        from_attributes = True


# ---------- Plans ----------

class ScoreComponent(BaseModel):
    label: str
    weight_pct: float
    raw_value: str
    contribution_pct: float


class PlannedRecipe(BaseModel):
    recipe: RecipeOut
    total_score: float
    components: list[ScoreComponent]


class DailyTargets(BaseModel):
    bmr: float
    tdee: float
    target_calories: float
    protein_g: float
    carbs_g: float
    fat_g: float


class MealPlanOut(BaseModel):
    week_start_date: date
    disclaimer: str = MEDICAL_DISCLAIMER
    daily_targets: DailyTargets
    days: dict[str, dict[str, PlannedRecipe]]


class WorkoutExercise(BaseModel):
    name: str
    sets: int
    reps: str
    intensity_note: str


class WorkoutDay(BaseModel):
    day_name: str
    focus: str
    exercises: list[WorkoutExercise]


class WorkoutPlanOut(BaseModel):
    week_start_date: date
    disclaimer: str = MEDICAL_DISCLAIMER
    goal: str
    experience_level: str
    days: dict[str, WorkoutDay]
