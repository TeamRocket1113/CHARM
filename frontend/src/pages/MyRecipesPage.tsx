import { useCallback, useEffect, useState } from "react";
import { DashboardLayout } from "../components/DashboardLayout";
import { GlassCard } from "../components/GlassCard";
import { RecipeSubmitForm } from "../components/RecipeSubmitForm";
import { RecipesApi, type RecipeSubmissionStatusOut } from "../lib/api";

const STATUS_COLORS: Record<string, string> = {
  valid: "var(--color-glass-teal)",
  invalid: "var(--color-pulse)",
  pending: "var(--color-signal)",
  folded_into_retrain: "var(--color-violet)",
};

export function MyRecipesPage() {
  const [submissions, setSubmissions] = useState<RecipeSubmissionStatusOut[]>([]);

  const load = useCallback(() => {
    RecipesApi.mySubmissions().then(setSubmissions).catch(() => setSubmissions([]));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <DashboardLayout title="My recipes" subtitle="Submit your own recipes — they're usable in your plans immediately.">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-[1.1fr_0.9fr]">
        <RecipeSubmitForm onSubmitted={load} />

        <GlassCard>
          <h2 className="font-display mb-4 text-lg font-semibold">Submission history</h2>
          {submissions.length === 0 && (
            <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
              No submissions yet — your recipes will show up here once submitted.
            </p>
          )}
          <div className="flex flex-col gap-3">
            {submissions.map((s) => (
              <div key={s.id} className="rounded-2xl border p-4" style={{ borderColor: "var(--border-glass)" }}>
                <div className="flex items-center justify-between">
                  <span className="font-data text-sm">{s.recipe_id ?? "—"}</span>
                  <span
                    className="rounded-full px-2.5 py-1 text-xs font-semibold text-white"
                    style={{ backgroundColor: STATUS_COLORS[s.status] ?? "var(--text-secondary)" }}
                  >
                    {s.status.replace(/_/g, " ")}
                  </span>
                </div>
                {s.validation_errors && (
                  <ul className="mt-2 flex flex-col gap-1 text-xs" style={{ color: "var(--color-pulse)" }}>
                    {s.validation_errors.map((e, i) => (
                      <li key={i}>
                        <strong>{e.field}:</strong> {e.reason}
                      </li>
                    ))}
                  </ul>
                )}
                {s.opted_in_to_sharing && (
                  <p className="mt-2 text-xs" style={{ color: "var(--text-secondary)" }}>
                    Opted in to shared model training
                    {s.retrain_batch_id ? ` — batch #${s.retrain_batch_id}` : " — awaiting batch"}
                  </p>
                )}
              </div>
            ))}
          </div>
        </GlassCard>
      </div>
    </DashboardLayout>
  );
}
