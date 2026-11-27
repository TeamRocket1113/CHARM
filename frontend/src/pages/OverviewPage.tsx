import { Link } from "react-router-dom";
import { DashboardLayout } from "../components/DashboardLayout";
import { MacroHero } from "../components/MacroHero";
import { GlassCard } from "../components/GlassCard";
import { useMealPlan, useWorkoutPlan } from "../hooks/usePlans";

export function OverviewPage() {
  const { plan: mealPlan, loading: mealLoading, error: mealError } = useMealPlan();
  const { plan: workoutPlan, loading: workoutLoading } = useWorkoutPlan();

  return (
    <DashboardLayout title="Overview" subtitle="Your targets and this week's plans, at a glance.">
      {mealError && (
        <GlassCard className="mb-6">
          <p className="text-sm" style={{ color: "var(--color-pulse)" }}>
            {mealError} — make sure your{" "}
            <Link to="/profile" className="underline">
              health profile
            </Link>{" "}
            is set up.
          </p>
        </GlassCard>
      )}

      {mealPlan && (
        <div className="mb-6">
          <MacroHero targets={mealPlan.daily_targets} />
        </div>
      )}

      {mealLoading && !mealPlan && <GlassCard>Loading your targets…</GlassCard>}

      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <GlassCard>
          <h2 className="font-display mb-3 text-lg font-semibold">This week's meals</h2>
          {mealLoading && <p style={{ color: "var(--text-secondary)" }}>Loading…</p>}
          {mealPlan && (
            <ul className="flex flex-col gap-2 text-sm">
              {Object.entries(mealPlan.days)
                .slice(0, 3)
                .map(([day, slots]) => (
                  <li key={day} className="flex justify-between">
                    <span style={{ color: "var(--text-secondary)" }}>{day}</span>
                    <span>{Object.values(slots)[0]?.recipe.recipe_name}</span>
                  </li>
                ))}
            </ul>
          )}
          <Link to="/meals" className="mt-4 inline-block text-sm font-medium underline" style={{ color: "var(--color-pulse)" }}>
            View full meal plan →
          </Link>
        </GlassCard>

        <GlassCard>
          <h2 className="font-display mb-3 text-lg font-semibold">This week's workouts</h2>
          {workoutLoading && <p style={{ color: "var(--text-secondary)" }}>Loading…</p>}
          {workoutPlan && (
            <ul className="flex flex-col gap-2 text-sm">
              {Object.entries(workoutPlan.days)
                .slice(0, 3)
                .map(([day, d]) => (
                  <li key={day} className="flex justify-between">
                    <span style={{ color: "var(--text-secondary)" }}>{day}</span>
                    <span>{d.focus}</span>
                  </li>
                ))}
            </ul>
          )}
          <Link to="/workouts" className="mt-4 inline-block text-sm font-medium underline" style={{ color: "var(--color-violet)" }}>
            View full workout plan →
          </Link>
        </GlassCard>
      </div>
    </DashboardLayout>
  );
}
