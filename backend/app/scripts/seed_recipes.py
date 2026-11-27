"""Step 2 of ingestion (spec §5): loads recipes.json into the database as
curated recipes. Safe to re-run — upserts by recipe_id.

Usage:
    python -m app.scripts.seed_recipes
"""
from __future__ import annotations

import json
from pathlib import Path

from app.core.database import SessionLocal
from app.models.models import Recipe

RECIPES_JSON_PATH = Path(__file__).resolve().parents[1] / "data" / "recipes.json"

RECIPE_FIELDS = [
    "recipe_id", "recipe_name", "cuisine", "food_type", "meal_type", "ingredients",
    "allergens", "is_gluten_free", "is_lactose_free", "preparation_time", "preparation",
    "calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "saturated_fat_g", "sugar_g",
    "glycemic_index", "iron_mg", "calcium_mg", "vitamin_d_mcg", "selenium_mcg",
    "vitamin_b12_mcg", "vitamin_c_mg", "sodium_mg", "potassium_mg",
    "suitable_for_diabetes", "suitable_for_thyroid", "suitable_for_weight_loss",
    "suitable_for_muscle_gain", "suitable_for_iron_deficiency", "recommended_for_weight_gain",
    "recommended_for_heart_health", "recommended_for_bp_management", "is_low_sodium",
]


def seed(json_path: Path = RECIPES_JSON_PATH) -> None:
    if not json_path.exists():
        raise FileNotFoundError(
            f"{json_path} not found — run `python -m app.scripts.export_dataset` first."
        )
    records = json.loads(json_path.read_text())

    db = SessionLocal()
    try:
        existing = {r.recipe_id: r for r in db.query(Recipe).filter(Recipe.is_curated.is_(True))}
        created, updated = 0, 0
        for rec in records:
            fields = {k: rec[k] for k in RECIPE_FIELDS}
            if rec["recipe_id"] in existing:
                for k, v in fields.items():
                    setattr(existing[rec["recipe_id"]], k, v)
                updated += 1
            else:
                db.add(Recipe(is_curated=True, **fields))
                created += 1
        db.commit()
        print(f"Seeded recipes: {created} created, {updated} updated.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
