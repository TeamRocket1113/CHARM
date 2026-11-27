import { useState } from "react";
import { GlassCard } from "./GlassCard";
import type { MealPlanOut, PlannedRecipe } from "../lib/api";

const SLOT_ORDER = ["Breakfast", "Lunch", "Dinner", "Snack"];

const SLOT_ACCENT: Record<string, string> = {
  Breakfast: "var(--color-signal)",
  Lunch: "var(--color-pulse)",
  Dinner: "var(--color-violet)",
  Snack: "var(--color-glass-teal)",
};

type PanelKey = "steps" | "why" | null;

function NutrientStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex flex-col items-center rounded-xl px-3 py-2" style={{ backgroundColor: "var(--bg-panel)" }}>
      <span className="font-data text-sm font-semibold">{value}</span>
      <span className="mt-0.5 text-[10px] uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
        {label}
      </span>
    </div>
  );
}

function RecipeCard({ slot, planned }: { slot: string; planned: PlannedRecipe }) {
  const [open, setOpen] = useState<PanelKey>(null);
  const { recipe } = planned;
  const accent = SLOT_ACCENT[slot] ?? "var(--color-pulse)";

  // The dataset writes preparation as a single numbered-sentence string
  // ("1. ... 2. ... 3. ..."). Split it into a proper step list for display.
  const steps = recipe.preparation
    .split(/(?=\d+\.\s)/)
    .map((s) => s.replace(/^\d+\.\s*/, "").trim())
    .filter(Boolean);

  const ingredientList = recipe.ingredients.split(",").map((i) => i.trim()).filter(Boolean);

  return (
    <div
      className="group overflow-hidden rounded-2xl border transition-all duration-200 hover:-translate-y-0.5 hover:shadow-lg"
      style={{ borderColor: "var(--border-glass)", backgroundColor: "var(--bg-panel)" }}
    >
      <div className="h-1" style={{ backgroundColor: accent }} />

      <div className="p-4">
        <div className="flex items-start justify-between gap-3">
          <div>
            <div className="text-xs font-semibold uppercase tracking-wide" style={{ color: accent }}>
              {slot}
            </div>
            <div className="mt-1 font-display text-base font-semibold leading-snug">{recipe.recipe_name}</div>
            <div className="mt-1 flex flex-wrap gap-1.5">
              {recipe.cuisine && (
                <span
                  className="rounded-full px-2 py-0.5 text-[11px] font-medium"
                  style={{ backgroundColor: "var(--bg-panel-solid)", color: "var(--text-secondary)" }}
                >
                  {recipe.cuisine}
                </span>
              )}
              <span
                className="rounded-full px-2 py-0.5 text-[11px] font-medium"
                style={{ backgroundColor: "var(--bg-panel-solid)", color: "var(--text-secondary)" }}
              >
                {recipe.food_type}
              </span>
              <span
                className="rounded-full px-2 py-0.5 text-[11px] font-medium"
                style={{ backgroundColor: "var(--bg-panel-solid)", color: "var(--text-secondary)" }}
              >
                {recipe.preparation_time} min
              </span>
            </div>
          </div>
          <div
            className="font-data shrink-0 rounded-full px-3 py-1.5 text-sm font-bold text-white"
            style={{ backgroundColor: accent }}
          >
            {planned.total_score.toFixed(0)}
          </div>
        </div>

        <div className="mt-4 grid grid-cols-4 gap-2">
          <NutrientStat label="kcal" value={String(recipe.calories)} />
          <NutrientStat label="protein" value={`${recipe.protein_g}g`} />
          <NutrientStat label="carbs" value={`${recipe.carbs_g}g`} />
          <NutrientStat label="fat" value={`${recipe.fat_g}g`} />
        </div>

        <div className="mt-4 flex gap-2 border-t pt-3" style={{ borderColor: "var(--border-glass)" }}>
          <button
            onClick={() => setOpen(open === "steps" ? null : "steps")}
            className="flex-1 rounded-lg py-2 text-xs font-semibold transition-colors"
            style={{
              backgroundColor: open === "steps" ? accent : "transparent",
              color: open === "steps" ? "#fff" : "var(--text-primary)",
              border: `1px solid ${open === "steps" ? accent : "var(--border-glass)"}`,
            }}
          >
            Recipe &amp; ingredients
          </button>
          <button
            onClick={() => setOpen(open === "why" ? null : "why")}
            className="flex-1 rounded-lg py-2 text-xs font-semibold transition-colors"
            style={{
              backgroundColor: open === "why" ? "var(--color-violet)" : "transparent",
              color: open === "why" ? "#fff" : "var(--text-primary)",
              border: `1px solid ${open === "why" ? "var(--color-violet)" : "var(--border-glass)"}`,
            }}
          >
            Why this recipe?
          </button>
        </div>

        {open === "steps" && (
          <div className="mt-4 flex flex-col gap-4">
            <div>
              <div className="mb-2 text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
                Ingredients
              </div>
              <div className="flex flex-wrap gap-1.5">
                {ingredientList.map((ing) => (
                  <span
                    key={ing}
                    className="rounded-full px-2.5 py-1 text-xs"
                    style={{ backgroundColor: "var(--bg-panel-solid)", border: "1px solid var(--border-glass)" }}
                  >
                    {ing}
                  </span>
                ))}
              </div>
            </div>
            <div>
              <div className="mb-2 text-xs font-semibold uppercase tracking-wide" style={{ color: "var(--text-secondary)" }}>
                Preparation
              </div>
              <ol className="flex flex-col gap-2">
                {steps.map((step, i) => (
                  <li key={i} className="flex gap-3 text-sm leading-snug">
                    <span
                      className="font-data mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-[11px] font-bold text-white"
                      style={{ backgroundColor: accent }}
                    >
                      {i + 1}
                    </span>
                    <span>{step}</span>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        )}

        {open === "why" && (
          <div className="mt-4 flex flex-col gap-2">
            {planned.components.map((c) => (
              <div key={c.label} className="flex items-start justify-between gap-3 text-xs">
                <div>
                  <span className="font-medium">{c.label}</span>{" "}
                  <span style={{ color: "var(--text-secondary)" }}>({c.weight_pct.toFixed(0)}% weight)</span>
                  <div style={{ color: "var(--text-secondary)" }}>{c.raw_value}</div>
                </div>
                <div className="font-data shrink-0">+{c.contribution_pct.toFixed(1)}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export function MealPlanView({ plan }: { plan: MealPlanOut }) {
  const dayNames = Object.keys(plan.days);
  const [activeDay, setActiveDay] = useState(dayNames[0]);

  return (
    <GlassCard>
      <div className="mb-5 flex flex-wrap gap-2">
        {dayNames.map((day) => (
          <button
            key={day}
            onClick={() => setActiveDay(day)}
            className="rounded-full px-4 py-2 text-sm font-medium transition-colors"
            style={{
              backgroundColor: activeDay === day ? "var(--color-pulse)" : "transparent",
              color: activeDay === day ? "#fff" : "var(--text-primary)",
              border: `1px solid ${activeDay === day ? "var(--color-pulse)" : "var(--border-glass)"}`,
            }}
          >
            {day}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {SLOT_ORDER.filter((slot) => plan.days[activeDay]?.[slot]).map((slot) => (
          <RecipeCard key={slot} slot={slot} planned={plan.days[activeDay][slot]} />
        ))}
      </div>
    </GlassCard>
  );
}