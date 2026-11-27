"""Rule-based 6-day split workout generator (spec §8). Deliberately not a
trained model — progression follows established exercise-science structure
(push/pull/legs x2), which is a poor fit for a black-box guesser.
"""
from __future__ import annotations

from app.models.models import ExperienceLevel, Goal
from app.schemas.schemas import WorkoutDay, WorkoutExercise

# --- Sets/intensity multiplier by experience level ---
EXPERIENCE_SET_MULTIPLIER: dict[ExperienceLevel, float] = {
    ExperienceLevel.beginner: 0.75,
    ExperienceLevel.intermediate: 1.0,
    ExperienceLevel.advanced: 1.25,
}
EXPERIENCE_INTENSITY_NOTE: dict[ExperienceLevel, str] = {
    ExperienceLevel.beginner: "moderate effort, 2-3 reps in reserve",
    ExperienceLevel.intermediate: "hard effort, 1-2 reps in reserve",
    ExperienceLevel.advanced: "near-failure on final set, 0-1 reps in reserve",
}

BASE_SETS = 3  # base working sets per exercise before the experience multiplier

# Goal-specific rep ranges (standard hypertrophy/strength/endurance zones).
GOAL_REP_RANGE: dict[Goal, str] = {
    Goal.weight_loss: "12-15",
    Goal.muscle_gain: "8-12",
    Goal.weight_gain: "6-10",
    Goal.maintenance: "10-12",
}

# Push/Pull/Legs x2 template — a standard 6-day split.
SPLIT_TEMPLATE: dict[str, tuple[str, list[str]]] = {
    "Monday": ("Push (Chest, Shoulders, Triceps)", [
        "Barbell Bench Press", "Overhead Press", "Incline Dumbbell Press",
        "Lateral Raise", "Triceps Pushdown",
    ]),
    "Tuesday": ("Pull (Back, Biceps)", [
        "Deadlift", "Pull-Up", "Barbell Row", "Face Pull", "Barbell Curl",
    ]),
    "Wednesday": ("Legs (Quads, Hamstrings, Glutes)", [
        "Back Squat", "Romanian Deadlift", "Leg Press", "Walking Lunge", "Calf Raise",
    ]),
    "Thursday": ("Push (Chest, Shoulders, Triceps)", [
        "Dumbbell Bench Press", "Arnold Press", "Cable Fly", "Rear Delt Fly", "Overhead Triceps Extension",
    ]),
    "Friday": ("Pull (Back, Biceps)", [
        "T-Bar Row", "Lat Pulldown", "Seated Cable Row", "Hammer Curl", "Shrug",
    ]),
    "Saturday": ("Legs (Quads, Hamstrings, Glutes) + Core", [
        "Front Squat", "Leg Curl", "Bulgarian Split Squat", "Hip Thrust", "Hanging Leg Raise",
    ]),
}
REST_DAY = "Sunday"

# Weight-loss plans add short conditioning finishers to each session.
WEIGHT_LOSS_FINISHER = "10-min incline treadmill walk or bike, steady moderate pace"


def generate_weekly_workout_plan(
    goal: Goal, experience_level: ExperienceLevel,
) -> dict[str, WorkoutDay]:
    """Build the full 6-day split (+ rest day) adjusted for goal and
    experience level."""
    multiplier = EXPERIENCE_SET_MULTIPLIER[experience_level]
    rep_range = GOAL_REP_RANGE[goal]
    intensity_note = EXPERIENCE_INTENSITY_NOTE[experience_level]

    days: dict[str, WorkoutDay] = {}
    for day_name, (focus, exercise_names) in SPLIT_TEMPLATE.items():
        exercises = [
            WorkoutExercise(
                name=name,
                sets=max(2, round(BASE_SETS * multiplier)),
                reps=rep_range,
                intensity_note=intensity_note,
            )
            for name in exercise_names
        ]
        if goal == Goal.weight_loss:
            exercises.append(
                WorkoutExercise(name="Conditioning finisher", sets=1, reps=WEIGHT_LOSS_FINISHER, intensity_note=intensity_note)
            )
        days[day_name] = WorkoutDay(day_name=day_name, focus=focus, exercises=exercises)

    days[REST_DAY] = WorkoutDay(day_name=REST_DAY, focus="Rest / active recovery", exercises=[
        WorkoutExercise(name="Light walk or mobility work", sets=1, reps="20-30 min", intensity_note="easy effort")
    ])
    return days
