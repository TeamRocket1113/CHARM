import { GlassCard } from "./GlassCard";
import { PulseRing } from "./PulseRing";
import type { DailyTargets } from "../lib/api";

const MACRO_ROWS: { key: keyof DailyTargets; label: string; color: string }[] = [
  { key: "protein_g", label: "Protein", color: "var(--color-pulse)" },
  { key: "carbs_g", label: "Carbs", color: "var(--color-signal)" },
  { key: "fat_g", label: "Fat", color: "var(--color-glass-teal)" },
];

export function MacroHero({ targets }: { targets: DailyTargets }) {
  return (
    <GlassCard className="flex flex-wrap items-center gap-10">
      <PulseRing size={160} color="var(--color-pulse)">
        <div className="flex flex-col items-center">
          <span className="font-data text-4xl font-semibold">{Math.round(targets.target_calories)}</span>
          <span className="mt-1 text-xs uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
            kcal / day
          </span>
        </div>
      </PulseRing>

      <div className="flex flex-1 flex-wrap gap-6">
        {MACRO_ROWS.map((row) => (
          <div key={row.key} className="min-w-[120px]">
            <div className="flex items-center gap-2">
              <span className="h-2 w-2 rounded-full" style={{ backgroundColor: row.color }} />
              <span className="text-sm" style={{ color: "var(--text-secondary)" }}>
                {row.label}
              </span>
            </div>
            <div className="font-data mt-1 text-xl font-medium">{Math.round(targets[row.key])}g</div>
          </div>
        ))}
        <div className="min-w-[120px]">
          <div className="text-sm" style={{ color: "var(--text-secondary)" }}>
            BMR / TDEE
          </div>
          <div className="font-data mt-1 text-xl font-medium">
            {Math.round(targets.bmr)} / {Math.round(targets.tdee)}
          </div>
        </div>
      </div>
    </GlassCard>
  );
}
