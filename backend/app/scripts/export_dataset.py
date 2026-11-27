"""Step 1 of ingestion (spec §5): reads the Recipes sheet from the source
xlsx and writes a normalized recipes.json. Kept separate from seeding so
re-seeding the DB doesn't require re-parsing the source file every time.

Usage:
    python -m app.scripts.export_dataset [path/to/recipes.xlsx]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

DEFAULT_XLSX_PATH = Path(__file__).resolve().parents[1] / "data" / "recipes.xlsx"
OUTPUT_JSON_PATH = Path(__file__).resolve().parents[1] / "data" / "recipes.json"
SHEET_NAME = "Recipes"

REQUIRED_COLUMNS = [
    "recipe_id", "recipe_name", "cuisine", "food_type", "meal_type", "ingredients",
    "allergens", "is_gluten_free", "is_lactose_free", "preparation_time", "preparation",
    "calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "saturated_fat_g", "sugar_g",
    "glycemic_index", "iron_mg", "calcium_mg", "vitamin_d_mcg", "selenium_mcg",
    "vitamin_b12_mcg", "vitamin_c_mg", "sodium_mg", "potassium_mg",
    "suitable_for_diabetes", "suitable_for_thyroid", "suitable_for_weight_loss",
    "suitable_for_muscle_gain", "suitable_for_iron_deficiency", "recommended_for_weight_gain",
    "recommended_for_heart_health", "recommended_for_bp_management", "is_low_sodium",
]

BOOLEAN_COLUMNS = [
    "is_gluten_free", "is_lactose_free", "suitable_for_diabetes", "suitable_for_thyroid",
    "suitable_for_weight_loss", "suitable_for_muscle_gain", "suitable_for_iron_deficiency",
    "recommended_for_weight_gain", "recommended_for_heart_health", "recommended_for_bp_management",
    "is_low_sodium",
]

STRING_TRUE_VALUES = {"true", "1", "yes"}


def _normalize_boolean(value) -> bool:
    """Handles the text-encoded TRUE/FALSE strings the source data may use,
    as well as native booleans if a given file already parses cleanly."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    return str(value).strip().lower() in STRING_TRUE_VALUES


def export(xlsx_path: Path = DEFAULT_XLSX_PATH, output_path: Path = OUTPUT_JSON_PATH) -> list[dict]:
    df = pd.read_excel(xlsx_path, sheet_name=SHEET_NAME)

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Source file {xlsx_path} is missing required column(s): {missing}. "
            f"Expected the Recipes sheet to contain: {REQUIRED_COLUMNS}"
        )

    for col in BOOLEAN_COLUMNS:
        df[col] = df[col].apply(_normalize_boolean)

    df["recipe_id"] = df["recipe_id"].astype(str)

    records = df.to_dict(orient="records")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(records, indent=2, default=str))
    print(f"Exported {len(records)} recipes from {xlsx_path} -> {output_path}")
    return records


if __name__ == "__main__":
    xlsx_arg = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_XLSX_PATH
    export(xlsx_arg)
