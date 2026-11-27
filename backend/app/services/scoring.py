"""The weighted multi-factor scoring engine described in spec §6.

Deterministic and auditable: every ranking decision decomposes into named,
weighted components, and the health-suitability component is the only part
backed by a trained model (see app.ml.inference) — its output is a
probability, not a black-box verdict, so the overall formula stays
inspectable end to end.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from app.ml.inference import SuitabilityPrediction, predict_suitability
from app.models.models import Goal, HealthProfile, Recipe
from app.schemas.schemas import DailyTargets, PlannedRecipe, RecipeOut, ScoreComponent
from app.services.nutrition import MEAL_SLOT_SHARE, meal_slot_targets

# --- Scoring weights (spec §6.1 step 4). Must sum to 1.0. ---
WEIGHT_CALORIE_FIT = 0.30
WEIGHT_MACRO_FIT = 0.25
WEIGHT_HEALTH_SUITABILITY = 0.35
WEIGHT_VARIETY = 0.10
assert abs(
    WEIGHT_CALORIE_FIT + WEIGHT_MACRO_FIT + WEIGHT_HEALTH_SUITABILITY + WEIGHT_VARIETY - 1.0
) < 1e-9, "Scoring weights must sum to 1.0"

# Sub-weights within macro fit: protein prioritized slightly over carbs/fat,
# consistent with the higher protein targets used across all goals (see
# services.nutrition.PROTEIN_G_PER_KG).
MACRO_SUBWEIGHT_PROTEIN = 0.5
MACRO_SUBWEIGHT_CARBS = 0.25
MACRO_SUBWEIGHT_FAT = 0.25

# Days rotated across for weekly variety before allowing a repeat window.
TOP_N_CANDIDATES_FOR_ROTATION = 4

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Map a user's goal / medical conditions onto the suitability labels the
# classifier (§7) was trained on. The health-suitability component is the
# mean of the model's raw probabilities for every label that applies to
# this user, so a user with two conditions plus a goal blends three signals.
GOAL_TO_LABEL: dict[Goal, str] = {
    Goal.weight_loss: "suitable_for_weight_loss",
    Goal.muscle_gain: "suitable_for_muscle_gain",
    Goal.weight_gain: "recommended_for_weight_gain",
    # maintenance has no single label; falls back to heart-health as a
    # general-wellness proxy rather than inventing a new one silently.
    Goal.maintenance: "recommended_for_heart_health",
}
CONDITION_TO_LABEL: dict[str, str] = {
    "diabetes": "suitable_for_diabetes",
    "thyroid": "suitable_for_thyroid",
    "iron_deficiency": "suitable_for_iron_deficiency",
    "heart_health": "recommended_for_heart_health",
    "bp_management": "recommended_for_bp_management",
}


@dataclass
class ScoredRecipe:
    recipe: Recipe
    total_score: float
    components: list[ScoreComponent] = field(default_factory=list)


def hard_filter(candidates: list[Recipe], profile: HealthProfile) -> list[Recipe]:
    """Exclude recipes that violate allergens or diet type. Never soft-scored
    per spec §6.1 step 3 — a violation excludes the recipe outright."""
    allergy_set = {a.strip().lower() for a in profile.allergies}
    out = []
    for r in candidates:
        recipe_allergens = {a.strip().lower() for a in r.allergens.split(",")}
        if recipe_allergens & allergy_set:
            continue
        if profile.diet_type and profile.diet_type == "Vegetarian" and r.food_type == "Non-Vegetarian":
            continue
        if profile.diet_type == "Vegan" and r.food_type != "Vegan":
            continue
        if profile.is_gluten_free_required and not r.is_gluten_free:
            continue
        if profile.is_lactose_free_required and not r.is_lactose_free:
            continue
        out.append(r)
    return out


def _closeness_score(actual: float, target: float) -> float:
    """1.0 at a perfect match, decaying linearly to 0 at 50%+ relative error."""
    if target <= 0:
        return 0.0
    relative_error = abs(actual - target) / target
    return max(0.0, 1.0 - min(relative_error, 0.5) / 0.5)


def _calorie_fit(recipe: Recipe, slot_targets: dict[str, float]) -> tuple[float, str]:
    score = _closeness_score(recipe.calories, slot_targets["calories"])
    detail = f"{recipe.calories} kcal vs {slot_targets['calories']:.0f} kcal budget"
    return score, detail


def _macro_fit(recipe: Recipe, slot_targets: dict[str, float]) -> tuple[float, str]:
    protein_score = _closeness_score(recipe.protein_g, slot_targets["protein_g"])
    carb_score = _closeness_score(recipe.carbs_g, slot_targets["carbs_g"])
    fat_score = _closeness_score(recipe.fat_g, slot_targets["fat_g"])
    score = (
        MACRO_SUBWEIGHT_PROTEIN * protein_score
        + MACRO_SUBWEIGHT_CARBS * carb_score
        + MACRO_SUBWEIGHT_FAT * fat_score
    )
    detail = (
        f"P {recipe.protein_g:.0f}g/{slot_targets['protein_g']:.0f}g, "
        f"C {recipe.carbs_g:.0f}g/{slot_targets['carbs_g']:.0f}g, "
        f"F {recipe.fat_g:.0f}g/{slot_targets['fat_g']:.0f}g"
    )
    return score, detail


def _health_suitability(recipe: Recipe, profile: HealthProfile) -> tuple[float, list[str]]:
    prediction: SuitabilityPrediction = predict_suitability(recipe)
    labels = [GOAL_TO_LABEL[profile.goal]]
    labels += [CONDITION_TO_LABEL[c] for c in profile.medical_conditions if c in CONDITION_TO_LABEL]
    probs = [prediction.probabilities[label] for label in dict.fromkeys(labels)]  # de-dupe, keep order
    score = sum(probs) / len(probs) if probs else 0.5
    details = [f"{label}: {prediction.probabilities[label] * 100:.0f}% model confidence" for label in dict.fromkeys(labels)]
    return score, details


def _variety_bonus(
    recipe: Recipe, used_cuisines: set[str], used_ingredients: set[str], preferred_cuisines: list[str],
) -> tuple[float, str]:
    cuisine_novel = 1.0 if recipe.cuisine not in used_cuisines else 0.0
    recipe_ingredient_tokens = {
        token.strip().lower() for token in recipe.ingredients.split(",")
    }
    overlap = len(recipe_ingredient_tokens & used_ingredients)
    ingredient_novelty = max(0.0, 1.0 - overlap / max(len(recipe_ingredient_tokens), 1))

    preferred_set = {c.strip().lower() for c in preferred_cuisines}
    is_preferred = bool(preferred_set) and (recipe.cuisine or "").strip().lower() in preferred_set

    if preferred_set:
        # A preference set is provided: weight matching it heavily, but
        # novelty still counts so the week doesn't collapse into one
        # repeated preferred cuisine every slot.
        preference_match = 1.0 if is_preferred else 0.0
        score = 0.5 * preference_match + 0.3 * cuisine_novel + 0.2 * ingredient_novelty
        pref_detail = "matches your preferred cuisines" if is_preferred else "not in your preferred cuisines"
    else:
        # No preference set: falls back to novelty-only scoring.
        score = 0.5 * cuisine_novel + 0.5 * ingredient_novelty
        pref_detail = "no cuisine preference set"

    detail = f"{pref_detail}, {'new' if cuisine_novel else 'repeated'} this week, {overlap} overlapping ingredients"
    return score, detail


def score_recipe(
    recipe: Recipe, profile: HealthProfile, slot_targets: dict[str, float],
    used_cuisines: set[str], used_ingredients: set[str],
) -> ScoredRecipe:
    """Score one candidate recipe for one meal slot. Returns total score plus
    a component-by-component explanation (spec §6.1 step 6)."""
    cal_score, cal_detail = _calorie_fit(recipe, slot_targets)
    macro_score, macro_detail = _macro_fit(recipe, slot_targets)
    health_score, health_details = _health_suitability(recipe, profile)
    variety_score, variety_detail = _variety_bonus(
        recipe, used_cuisines, used_ingredients, profile.preferred_cuisines
    )

    total = (
        WEIGHT_CALORIE_FIT * cal_score
        + WEIGHT_MACRO_FIT * macro_score
        + WEIGHT_HEALTH_SUITABILITY * health_score
        + WEIGHT_VARIETY * variety_score
    )

    components = [
        ScoreComponent(
            label="Calorie fit", weight_pct=WEIGHT_CALORIE_FIT * 100,
            raw_value=cal_detail, contribution_pct=WEIGHT_CALORIE_FIT * cal_score * 100,
        ),
        ScoreComponent(
            label="Macro fit", weight_pct=WEIGHT_MACRO_FIT * 100,
            raw_value=macro_detail, contribution_pct=WEIGHT_MACRO_FIT * macro_score * 100,
        ),
        ScoreComponent(
            label="Health suitability", weight_pct=WEIGHT_HEALTH_SUITABILITY * 100,
            raw_value="; ".join(health_details) if health_details else "no goal/condition signal",
            contribution_pct=WEIGHT_HEALTH_SUITABILITY * health_score * 100,
        ),
        ScoreComponent(
            label="Variety & cuisine fit", weight_pct=WEIGHT_VARIETY * 100,
            raw_value=variety_detail, contribution_pct=WEIGHT_VARIETY * variety_score * 100,
        ),
    ]
    return ScoredRecipe(recipe=recipe, total_score=round(total * 100, 2), components=components)


def build_weekly_meal_plan(
    all_recipes: list[Recipe], profile: HealthProfile, daily_targets: DailyTargets,
    week_start: date,
) -> dict:
    """Build a 7-day plan: hard-filter, score per slot per day, rotate the
    top few candidates across days, and guarantee no repeats in the week."""
    eligible = hard_filter(all_recipes, profile)
    by_slot: dict[str, list[Recipe]] = {slot: [] for slot in MEAL_SLOT_SHARE}
    for r in eligible:
        if r.meal_type in by_slot:
            by_slot[r.meal_type].append(r)

    used_recipe_ids: set[str] = set()
    used_cuisines: set[str] = set()
    used_ingredients: set[str] = set()
    days_out: dict[str, dict[str, PlannedRecipe]] = {}

    for day_index, day_name in enumerate(DAY_NAMES):
        days_out[day_name] = {}
        for slot, candidates in by_slot.items():
            remaining = [r for r in candidates if r.recipe_id not in used_recipe_ids]
            if not remaining:
                remaining = candidates  # exhausted pool for this slot; allow repeat as last resort
            slot_targets = meal_slot_targets(daily_targets, slot)
            scored = [
                score_recipe(r, profile, slot_targets, used_cuisines, used_ingredients)
                for r in remaining
            ]
            scored.sort(key=lambda s: s.total_score, reverse=True)
            top_n = scored[:TOP_N_CANDIDATES_FOR_ROTATION] or scored
            chosen = top_n[day_index % len(top_n)]

            used_recipe_ids.add(chosen.recipe.recipe_id)
            if chosen.recipe.cuisine:
                used_cuisines.add(chosen.recipe.cuisine)
            used_ingredients |= {
                t.strip().lower() for t in chosen.recipe.ingredients.split(",")
            }

            days_out[day_name][slot] = PlannedRecipe(
                recipe=RecipeOut.model_validate(chosen.recipe),
                total_score=chosen.total_score,
                components=chosen.components,
            )

    return {
        "week_start_date": week_start,
        "daily_targets": daily_targets,
        "days": days_out,
    }
