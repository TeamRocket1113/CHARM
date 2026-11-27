"""Synchronous validation for user-submitted recipes (spec §9). Every
failure names the specific field and reason — never a generic rejection.
"""
from __future__ import annotations

from app.schemas.schemas import ALLOWED_ALLERGENS, ALLOWED_FOOD_TYPES, ALLOWED_MEAL_TYPES, RecipeSubmissionIn

# Macro/calorie consistency check tolerance (spec §9).
MACRO_CALORIE_TOLERANCE_PCT = 0.15
KCAL_PER_G_PROTEIN = 4.0
KCAL_PER_G_CARB = 4.0
KCAL_PER_G_FAT = 9.0

# Plausible per-serving ranges — generous bounds around what a single
# serving of real food looks like, to catch obvious data-entry errors
# without being clinically prescriptive.
PLAUSIBLE_RANGES: dict[str, tuple[float, float]] = {
    "calories": (30, 1500),
    "protein_g": (0, 120),
    "carbs_g": (0, 200),
    "fat_g": (0, 100),
    "sodium_mg": (0, 3000),
    "preparation_time": (1, 180),
}


class ValidationError(Exception):
    def __init__(self, errors: list[dict[str, str]]) -> None:
        self.errors = errors
        super().__init__(str(errors))


def validate_submission(payload: RecipeSubmissionIn) -> None:
    """Raises ValidationError with a list of {field, reason} dicts, or
    returns None if the submission is valid."""
    errors: list[dict[str, str]] = []

    # Controlled vocabulary (already partly enforced by Pydantic validators,
    # re-checked here so all vocabulary errors surface together).
    if payload.food_type not in ALLOWED_FOOD_TYPES:
        errors.append({"field": "food_type", "reason": f"must be one of {sorted(ALLOWED_FOOD_TYPES)}"})
    if payload.meal_type not in ALLOWED_MEAL_TYPES:
        errors.append({"field": "meal_type", "reason": f"must be one of {sorted(ALLOWED_MEAL_TYPES)}"})
    submitted_allergens = {a.strip() for a in payload.allergens.split(",")}
    unknown_allergens = submitted_allergens - ALLOWED_ALLERGENS
    if unknown_allergens:
        errors.append({
            "field": "allergens",
            "reason": f"unrecognized values {sorted(unknown_allergens)}; must be from {sorted(ALLOWED_ALLERGENS)}",
        })

    # Plausible per-serving ranges.
    for field_name, (lo, hi) in PLAUSIBLE_RANGES.items():
        value = getattr(payload, field_name)
        if not (lo <= value <= hi):
            errors.append({
                "field": field_name,
                "reason": f"{value} is outside the plausible per-serving range [{lo}, {hi}]",
            })

    # Macro/calorie consistency: protein*4 + carbs*4 + fat*9 within tolerance of stated calories.
    macro_calories = (
        payload.protein_g * KCAL_PER_G_PROTEIN
        + payload.carbs_g * KCAL_PER_G_CARB
        + payload.fat_g * KCAL_PER_G_FAT
    )
    if payload.calories > 0:
        relative_diff = abs(macro_calories - payload.calories) / payload.calories
        if relative_diff > MACRO_CALORIE_TOLERANCE_PCT:
            errors.append({
                "field": "calories",
                "reason": (
                    f"macros imply ~{macro_calories:.0f} kcal but calories={payload.calories} "
                    f"({relative_diff * 100:.0f}% off, tolerance is {MACRO_CALORIE_TOLERANCE_PCT * 100:.0f}%)"
                ),
            })

    if not payload.ingredients.strip():
        errors.append({"field": "ingredients", "reason": "must not be empty"})
    if not payload.preparation.strip():
        errors.append({"field": "preparation", "reason": "must not be empty"})

    if errors:
        raise ValidationError(errors)
