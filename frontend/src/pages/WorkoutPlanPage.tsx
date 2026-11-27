import { DashboardLayout } from "../components/DashboardLayout";
import { GlassCard } from "../components/GlassCard";
import { WorkoutPlanView } from "../components/WorkoutPlanView";
import { useWorkoutPlan } from "../hooks/usePlans";

export function WorkoutPlanPage() {
  const { plan, loading, error, regenerate } = useWorkoutPlan();

  return (
    <DashboardLayout title="6-day workout plan" subtitle={plan?.disclaimer ?? "General fitness information only."}>
      <div className="mb-4 flex justify-end">
        <button
          onClick={() => regenerate()}
          disabled={loading}
          className="rounded-full px-5 py-2.5 text-sm font-semibold text-white transition-opacity disabled:opacity-50"
          style={{ backgroundColor: "var(--color-violet)" }}
        >
          {loading ? "Generating…" : "Regenerate plan"}
        </button>
      </div>

      {error && (
        <GlassCard className="mb-4">
          <p className="text-sm" style={{ color: "var(--color-pulse)" }}>{error}</p>
        </GlassCard>
      )}

      {plan ? (
        <WorkoutPlanView plan={plan} onExperienceChange={(level) => regenerate(level)} />
      ) : (
        <GlassCard>Loading your workout plan…</GlassCard>
      )}
    </DashboardLayout>
  );
}
