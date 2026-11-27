"""BMR / TDEE / macro-target computation.

All clinical/physiological constants are named and cited per spec §1 —
never inline magic numbers.
"""
from __future__ import annotations

from datetime import date
from typing import Literal

from app.models.models import ActivityLevel, Goal, Sex
from app.schemas.schemas import DailyTargets

# --- Mifflin-St Jeor equation constants ---
# Source: Mifflin MD, St Jeor ST, et al. "A new predictive equation for
# resting energy expenditure in healthy individuals." Am J Clin Nutr, 1990.
MIFFLIN_WEIGHT_COEFFICIENT = 10.0        # kcal per kg body weight
MIFFLIN_HEIGHT_COEFFICIENT = 6.25        # kcal per cm height
MIFFLIN_AGE_COEFFICIENT = 5.0            # kcal per year of age
MIFFLIN_MALE_CONSTANT = 5.0
MIFFLIN_FEMALE_CONSTANT = -161.0

# --- Activity multipliers (standard TDEE multiplier table) ---
ACTIVITY_MULTIPLIERS: dict[ActivityLevel, float] = {
    ActivityLevel.sedentary: 1.2,
    ActivityLevel.light: 1.375,
    ActivityLevel.moderate: 1.55,
    ActivityLevel.active: 1.725,
    ActivityLevel.very_active: 1.9,
}

# --- Goal-based calorie adjustment ---
# A ~500 kcal/day deficit/surplus targets roughly 0.45 kg/week of change,
# a widely used conservative default (e.g. CDC "Healthy Weight" guidance).
WEIGHT_LOSS_DEFICIT_KCAL = 500.0
WEIGHT_GAIN_SURPLUS_KCAL = 350.0     # smaller, lean-gain-oriented surplus
MUSCLE_GAIN_SURPLUS_KCAL = 250.0     # conservative surplus to favor lean mass

# --- Macro targets ---
# Protein target driven by bodyweight per AND/ISSN ranges for active adults.
PROTEIN_G_PER_KG: dict[Goal, float] = {
    Goal.weight_loss: 1.8,      # higher protein preserves lean mass in a deficit
    Goal.muscle_gain: 2.0,
    Goal.weight_gain: 1.6,
    Goal.maintenance: 1.4,
}
FAT_PCT_OF_CALORIES = 0.30   # AHA-consistent moderate fat intake
KCAL_PER_G_PROTEIN = 4.0
KCAL_PER_G_CARB = 4.0
KCAL_PER_G_FAT = 9.0

# --- Meal-slot calorie/macro split (configurable, not hardcoded in logic) ---
MEAL_SLOT_SHARE: dict[str, float] = {
    "Breakfast": 0.25,
    "Lunch": 0.35,
    "Dinner": 0.30,
    "Snack": 0.10,
}


def _age_years(dob: date, on: date | None = None) -> int:
    on = on or date.today()
    years = on.year - dob.year - ((on.month, on.day) < (dob.month, dob.day))
    return max(years, 1)


def compute_bmr(sex: Sex, weight_kg: float, height_cm: float, dob: date) -> float:
    """Mifflin-St Jeor BMR in kcal/day."""
    age = _age_years(dob)
    base = (
        MIFFLIN_WEIGHT_COEFFICIENT * weight_kg
        + MIFFLIN_HEIGHT_COEFFICIENT * height_cm
        - MIFFLIN_AGE_COEFFICIENT * age
    )
    constant = MIFFLIN_MALE_CONSTANT if sex == Sex.male else MIFFLIN_FEMALE_CONSTANT
    return base + constant


def compute_tdee(bmr: float, activity_level: ActivityLevel) -> float:
    """Total daily energy expenditure = BMR x activity multiplier."""
    return bmr * ACTIVITY_MULTIPLIERS[activity_level]


def compute_target_calories(tdee: float, goal: Goal) -> float:
    """Goal-adjusted daily calorie target."""
    if goal == Goal.weight_loss:
        return max(tdee - WEIGHT_LOSS_DEFICIT_KCAL, 1200.0)  # floor for safety
    if goal == Goal.weight_gain:
        return tdee + WEIGHT_GAIN_SURPLUS_KCAL
    if goal == Goal.muscle_gain:
        return tdee + MUSCLE_GAIN_SURPLUS_KCAL
    return tdee  # maintenance


def compute_macro_targets(target_calories: float, weight_kg: float, goal: Goal) -> dict[str, float]:
    """Protein from g/kg target, fat as % of calories, carbs as the remainder."""
    protein_g = PROTEIN_G_PER_KG[goal] * weight_kg
    protein_kcal = protein_g * KCAL_PER_G_PROTEIN

    fat_kcal = target_calories * FAT_PCT_OF_CALORIES
    fat_g = fat_kcal / KCAL_PER_G_FAT

    carb_kcal = max(target_calories - protein_kcal - fat_kcal, 0.0)
    carbs_g = carb_kcal / KCAL_PER_G_CARB

    return {"protein_g": protein_g, "carbs_g": carbs_g, "fat_g": fat_g}


def compute_daily_targets(
    sex: Sex, weight_kg: float, height_cm: float, dob: date,
    activity_level: ActivityLevel, goal: Goal,
) -> DailyTargets:
    """Full pipeline: BMR -> TDEE -> target calories -> macro targets."""
    bmr = compute_bmr(sex, weight_kg, height_cm, dob)
    tdee = compute_tdee(bmr, activity_level)
    target_calories = compute_target_calories(tdee, goal)
    macros = compute_macro_targets(target_calories, weight_kg, goal)
    return DailyTargets(
        bmr=round(bmr, 1),
        tdee=round(tdee, 1),
        target_calories=round(target_calories, 1),
        protein_g=round(macros["protein_g"], 1),
        carbs_g=round(macros["carbs_g"], 1),
        fat_g=round(macros["fat_g"], 1),
    )


def meal_slot_targets(daily: DailyTargets, meal_type: str) -> dict[str, float]:
    """Split daily targets into a per-meal-slot budget using MEAL_SLOT_SHARE."""
    share = MEAL_SLOT_SHARE[meal_type]
    return {
        "calories": daily.target_calories * share,
        "protein_g": daily.protein_g * share,
        "carbs_g": daily.carbs_g * share,
        "fat_g": daily.fat_g * share,
    }
