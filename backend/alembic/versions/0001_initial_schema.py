"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-07-18
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

sex_enum = sa.Enum("male", "female", name="sex")
activity_enum = sa.Enum("sedentary", "light", "moderate", "active", "very_active", name="activitylevel")
goal_enum = sa.Enum("weight_loss", "muscle_gain", "weight_gain", "maintenance", name="goal")
experience_enum = sa.Enum("beginner", "intermediate", "advanced", name="experiencelevel")
submission_status_enum = sa.Enum(
    "pending", "valid", "invalid", "folded_into_retrain", name="recipesubmissionstatus"
)


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String(255), unique=True, nullable=False, index=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "health_profiles",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), unique=True, nullable=False),
        sa.Column("sex", sex_enum, nullable=False),
        sa.Column("date_of_birth", sa.Date, nullable=False),
        sa.Column("height_cm", sa.Float, nullable=False),
        sa.Column("weight_kg", sa.Float, nullable=False),
        sa.Column("activity_level", activity_enum, nullable=False),
        sa.Column("goal", goal_enum, nullable=False),
        sa.Column("experience_level", experience_enum, nullable=False, server_default="beginner"),
        sa.Column("allergies", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("medical_conditions", sa.JSON, nullable=False, server_default="[]"),
        sa.Column("diet_type", sa.String(50), nullable=True),
        sa.Column("is_gluten_free_required", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("is_lactose_free_required", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("lab_values", sa.JSON, nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "recipes",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("recipe_id", sa.String(20), unique=True, nullable=False, index=True),
        sa.Column("recipe_name", sa.String(255), nullable=False),
        sa.Column("cuisine", sa.String(100), nullable=True),
        sa.Column("food_type", sa.String(50), nullable=False),
        sa.Column("meal_type", sa.String(20), nullable=False),
        sa.Column("ingredients", sa.Text, nullable=False),
        sa.Column("allergens", sa.String(255), nullable=False, server_default="None detected"),
        sa.Column("is_gluten_free", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("is_lactose_free", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("preparation_time", sa.Integer, nullable=False),
        sa.Column("preparation", sa.Text, nullable=False),
        sa.Column("calories", sa.Integer, nullable=False),
        sa.Column("protein_g", sa.Float, nullable=False),
        sa.Column("carbs_g", sa.Float, nullable=False),
        sa.Column("fat_g", sa.Float, nullable=False),
        sa.Column("fiber_g", sa.Float, nullable=False),
        sa.Column("saturated_fat_g", sa.Float, nullable=False),
        sa.Column("sugar_g", sa.Float, nullable=False),
        sa.Column("glycemic_index", sa.Integer, nullable=False),
        sa.Column("iron_mg", sa.Float, nullable=False),
        sa.Column("calcium_mg", sa.Float, nullable=False),
        sa.Column("vitamin_d_mcg", sa.Float, nullable=False),
        sa.Column("selenium_mcg", sa.Float, nullable=False),
        sa.Column("vitamin_b12_mcg", sa.Float, nullable=False),
        sa.Column("vitamin_c_mg", sa.Float, nullable=False),
        sa.Column("sodium_mg", sa.Float, nullable=False),
        sa.Column("potassium_mg", sa.Float, nullable=False),
        sa.Column("suitable_for_diabetes", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("suitable_for_thyroid", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("suitable_for_weight_loss", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("suitable_for_muscle_gain", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("suitable_for_iron_deficiency", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("recommended_for_weight_gain", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("recommended_for_heart_health", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("recommended_for_bp_management", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("is_low_sodium", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("is_curated", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("owner_user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("is_shared", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "retrain_batches",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("triggered_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("recipe_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("status", sa.String(20), nullable=False, server_default="running"),
        sa.Column("checkpoint_path", sa.String(255), nullable=True),
        sa.Column("held_out_metrics", sa.JSON, nullable=True),
    )

    op.create_table(
        "recipe_submissions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("recipe_id", sa.String(20), nullable=True),
        sa.Column("status", submission_status_enum, nullable=False, server_default="pending"),
        sa.Column("validation_errors", sa.JSON, nullable=True),
        sa.Column("opted_in_to_sharing", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("retrain_batch_id", sa.Integer, sa.ForeignKey("retrain_batches.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "meal_plans",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("week_start_date", sa.Date, nullable=False),
        sa.Column("daily_targets", sa.JSON, nullable=False),
        sa.Column("days", sa.JSON, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "week_start_date", name="uq_user_week"),
    )

    op.create_table(
        "workout_plans",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("week_start_date", sa.Date, nullable=False),
        sa.Column("goal", sa.String(50), nullable=False),
        sa.Column("experience_level", sa.String(50), nullable=False),
        sa.Column("days", sa.JSON, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "week_start_date", name="uq_user_week_workout"),
    )


def downgrade() -> None:
    op.drop_table("workout_plans")
    op.drop_table("meal_plans")
    op.drop_table("recipe_submissions")
    op.drop_table("retrain_batches")
    op.drop_table("recipes")
    op.drop_table("health_profiles")
    op.drop_table("users")
    sex_enum.drop(op.get_bind(), checkfirst=True)
    activity_enum.drop(op.get_bind(), checkfirst=True)
    goal_enum.drop(op.get_bind(), checkfirst=True)
    experience_enum.drop(op.get_bind(), checkfirst=True)
    submission_status_enum.drop(op.get_bind(), checkfirst=True)
