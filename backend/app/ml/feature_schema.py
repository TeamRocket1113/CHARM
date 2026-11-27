"""Single source of truth for the suitability classifier's feature and label
ordering, imported by both the training script and the inference module so
they can never drift apart.
"""

# 16 nutrient features, in a fixed order (spec §5 / §7).
NUTRIENT_FEATURES: list[str] = [
    "calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "saturated_fat_g",
    "sugar_g", "glycemic_index", "iron_mg", "calcium_mg", "vitamin_d_mcg",
    "selenium_mcg", "vitamin_b12_mcg", "vitamin_c_mg", "sodium_mg", "potassium_mg",
]

# 9 multi-label suitability targets (spec §5), used directly as training
# labels rather than re-derived thresholds.
SUITABILITY_LABELS: list[str] = [
    "suitable_for_diabetes", "suitable_for_thyroid", "suitable_for_weight_loss",
    "suitable_for_muscle_gain", "suitable_for_iron_deficiency",
    "recommended_for_weight_gain", "recommended_for_heart_health",
    "recommended_for_bp_management", "is_low_sodium",
]
