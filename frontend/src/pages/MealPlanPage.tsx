import { DashboardLayout } from "../components/DashboardLayout";
import { GlassCard } from "../components/GlassCard";
import { MealPlanView } from "../components/MealPlanView";
import { useMealPlan } from "../hooks/usePlans";

export function MealPlanPage() {
  const { plan, loading, error, regenerate } = useMealPlan();

  return (
    <DashboardLayout title="7-day meal plan" subtitle={plan?.disclaimer ?? "General nutrition information only."}>
      <div className="mb-4 flex justify-end">
        <button
          onClick={regenerate}
          disabled={loading}
          className="rounded-full px-5 py-2.5 text-sm font-semibold text-white transition-opacity disabled:opacity-50"
          style={{ backgroundColor: "var(--color-pulse)" }}
        >
          {loading ? "Generating…" : "Regenerate plan"}
        </button>
      </div>

      {error && (
        <GlassCard className="mb-4">
          <p className="text-sm" style={{ color: "var(--color-pulse)" }}>{error}</p>
        </GlassCard>
      )}

      {plan ? <MealPlanView plan={plan} /> : <GlassCard>Loading your meal plan…</GlassCard>}
    </DashboardLayout>
  );
}
