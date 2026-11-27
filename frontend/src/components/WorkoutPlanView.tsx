import { useState } from "react";
import { GlassCard } from "./GlassCard";
import type { WorkoutPlanOut } from "../lib/api";

const EXPERIENCE_LEVELS = ["beginner", "intermediate", "advanced"] as const;

export function WorkoutPlanView({
  plan,
  onExperienceChange,
}: {
  plan: WorkoutPlanOut;
  onExperienceChange: (level: string) => void;
}) {
  const dayNames = Object.keys(plan.days);
  const [activeDay, setActiveDay] = useState(dayNames[0]);
  const day = plan.days[activeDay];

  return (
    <GlassCard>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-2">
          {dayNames.map((d) => (
            <button
              key={d}
              onClick={() => setActiveDay(d)}
              className="rounded-full px-4 py-2 text-sm font-medium transition-colors"
              style={{
                backgroundColor: activeDay === d ? "var(--color-violet)" : "transparent",
                color: activeDay === d ? "#fff" : "var(--text-primary)",
                border: `1px solid ${activeDay === d ? "var(--color-violet)" : "var(--border-glass)"}`,
              }}
            >
              {d.slice(0, 3)}
            </button>
          ))}
        </div>

        <select
          value={plan.experience_level}
          onChange={(e) => onExperienceChange(e.target.value)}
          className="glass-panel rounded-full px-4 py-2 text-sm font-medium"
          style={{ color: "var(--text-primary)" }}
        >
          {EXPERIENCE_LEVELS.map((lvl) => (
            <option key={lvl} value={lvl}>
              {lvl[0].toUpperCase() + lvl.slice(1)}
            </option>
          ))}
        </select>
      </div>

      <div className="mb-4">
        <div className="text-xs font-medium uppercase tracking-wide" style={{ color: "var(--color-violet)" }}>
          {activeDay}
        </div>
        <div className="font-display text-lg font-semibold">{day?.focus}</div>
      </div>

      <div className="flex flex-col gap-3">
        {day?.exercises.map((ex) => (
          <div
            key={ex.name}
            className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border p-4"
            style={{ borderColor: "var(--border-glass)" }}
          >
            <div>
              <div className="font-medium">{ex.name}</div>
              <div className="text-xs" style={{ color: "var(--text-secondary)" }}>
                {ex.intensity_note}
              </div>
            </div>
            <div className="font-data text-sm">
              {ex.sets} × {ex.reps}
            </div>
          </div>
        ))}
      </div>
    </GlassCard>
  );
}
