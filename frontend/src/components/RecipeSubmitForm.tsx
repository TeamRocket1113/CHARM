import { useState, type FormEvent } from "react";
import { ApiError, RecipesApi } from "../lib/api";
import { GlassCard } from "./GlassCard";

const FOOD_TYPES = ["Vegetarian", "Non-Vegetarian", "Vegan"];
const MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snack"];
const ALLERGEN_OPTIONS = ["None detected", "Fish", "Dairy", "Shellfish", "Gluten", "Nuts", "Egg", "Soy"];

const NUMBER_FIELDS = [
  "preparation_time", "calories", "protein_g", "carbs_g", "fat_g", "fiber_g",
  "saturated_fat_g", "sugar_g", "glycemic_index", "iron_mg", "calcium_mg",
  "vitamin_d_mcg", "selenium_mcg", "vitamin_b12_mcg", "vitamin_c_mg", "sodium_mg", "potassium_mg",
] as const;

const DEFAULT_FORM = {
  recipe_name: "", cuisine: "", food_type: "Vegetarian", meal_type: "Lunch",
  ingredients: "", allergens: "None detected", is_gluten_free: false, is_lactose_free: false,
  preparation_time: 20, preparation: "", calories: 400, protein_g: 20, carbs_g: 40, fat_g: 12,
  fiber_g: 5, saturated_fat_g: 2, sugar_g: 5, glycemic_index: 45, iron_mg: 2, calcium_mg: 100,
  vitamin_d_mcg: 0, selenium_mcg: 10, vitamin_b12_mcg: 0, vitamin_c_mg: 10, sodium_mg: 400,
  potassium_mg: 400, opt_in_to_sharing: false,
};

export function RecipeSubmitForm({ onSubmitted }: { onSubmitted: () => void }) {
  const [form, setForm] = useState(DEFAULT_FORM);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);

  function update<K extends keyof typeof DEFAULT_FORM>(key: K, value: (typeof DEFAULT_FORM)[K]) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setFieldErrors({});
    setSuccess(null);
    try {
      const result = await RecipesApi.submit(form);
      setSuccess(`Submitted as ${result.recipe_id} — usable in your plans right away.`);
      setForm(DEFAULT_FORM);
      onSubmitted();
    } catch (err) {
      if (err instanceof ApiError && Array.isArray(err.detail)) {
        const errors: Record<string, string> = {};
        for (const fieldErr of err.detail as { field: string; reason: string }[]) {
          errors[fieldErr.field] = fieldErr.reason;
        }
        setFieldErrors(errors);
      } else {
        setFieldErrors({ _general: "Something went wrong submitting this recipe." });
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <GlassCard>
      <form onSubmit={handleSubmit} className="flex flex-col gap-5">
        <div>
          <label className="mb-1 block text-sm font-medium">Recipe name</label>
          <input
            required
            value={form.recipe_name}
            onChange={(e) => update("recipe_name", e.target.value)}
            className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
            style={{ borderColor: "var(--border-glass)" }}
          />
          {fieldErrors.recipe_name && <p className="mt-1 text-xs" style={{ color: "var(--color-pulse)" }}>{fieldErrors.recipe_name}</p>}
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="mb-1 block text-sm font-medium">Cuisine</label>
            <input
              value={form.cuisine}
              onChange={(e) => update("cuisine", e.target.value)}
              className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
              style={{ borderColor: "var(--border-glass)" }}
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium">Food type</label>
            <select
              value={form.food_type}
              onChange={(e) => update("food_type", e.target.value)}
              className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
              style={{ borderColor: "var(--border-glass)" }}
            >
              {FOOD_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
            {fieldErrors.food_type && <p className="mt-1 text-xs" style={{ color: "var(--color-pulse)" }}>{fieldErrors.food_type}</p>}
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="mb-1 block text-sm font-medium">Meal type</label>
            <select
              value={form.meal_type}
              onChange={(e) => update("meal_type", e.target.value)}
              className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
              style={{ borderColor: "var(--border-glass)" }}
            >
              {MEAL_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
            {fieldErrors.meal_type && <p className="mt-1 text-xs" style={{ color: "var(--color-pulse)" }}>{fieldErrors.meal_type}</p>}
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium">Allergens</label>
            <select
              value={form.allergens}
              onChange={(e) => update("allergens", e.target.value)}
              className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
              style={{ borderColor: "var(--border-glass)" }}
            >
              {ALLERGEN_OPTIONS.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
            {fieldErrors.allergens && <p className="mt-1 text-xs" style={{ color: "var(--color-pulse)" }}>{fieldErrors.allergens}</p>}
          </div>
        </div>

        <div className="flex gap-6">
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={form.is_gluten_free} onChange={(e) => update("is_gluten_free", e.target.checked)} />
            Gluten-free
          </label>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={form.is_lactose_free} onChange={(e) => update("is_lactose_free", e.target.checked)} />
            Lactose-free
          </label>
        </div>

        <div>
          <label className="mb-1 block text-sm font-medium">Ingredients</label>
          <textarea
            required
            rows={2}
            value={form.ingredients}
            onChange={(e) => update("ingredients", e.target.value)}
            className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
            style={{ borderColor: "var(--border-glass)" }}
          />
          {fieldErrors.ingredients && <p className="mt-1 text-xs" style={{ color: "var(--color-pulse)" }}>{fieldErrors.ingredients}</p>}
        </div>

        <div>
          <label className="mb-1 block text-sm font-medium">Preparation</label>
          <textarea
            required
            rows={3}
            value={form.preparation}
            onChange={(e) => update("preparation", e.target.value)}
            className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
            style={{ borderColor: "var(--border-glass)" }}
          />
          {fieldErrors.preparation && <p className="mt-1 text-xs" style={{ color: "var(--color-pulse)" }}>{fieldErrors.preparation}</p>}
        </div>

        <div className="grid grid-cols-3 gap-4 sm:grid-cols-4">
          {NUMBER_FIELDS.map((field) => (
            <div key={field}>
              <label className="mb-1 block text-xs" style={{ color: "var(--text-secondary)" }}>
                {field.replace(/_/g, " ")}
              </label>
              <input
                type="number"
                step="any"
                value={form[field]}
                onChange={(e) => update(field, Number(e.target.value))}
                className="font-data w-full rounded-xl border bg-transparent px-2 py-1.5 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              />
              {fieldErrors[field] && <p className="mt-1 text-xs" style={{ color: "var(--color-pulse)" }}>{fieldErrors[field]}</p>}
            </div>
          ))}
        </div>

        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={form.opt_in_to_sharing} onChange={(e) => update("opt_in_to_sharing", e.target.checked)} />
          Share this recipe to help improve CHARM's model for everyone (visible to other users once folded into a retrain)
        </label>

        {fieldErrors._general && <p className="text-sm" style={{ color: "var(--color-pulse)" }}>{fieldErrors._general}</p>}
        {success && <p className="text-sm" style={{ color: "var(--color-glass-teal)" }}>{success}</p>}

        <button
          type="submit"
          disabled={submitting}
          className="rounded-full px-6 py-3 text-sm font-semibold text-white transition-opacity disabled:opacity-50"
          style={{ backgroundColor: "var(--color-pulse)" }}
        >
          {submitting ? "Submitting…" : "Submit recipe"}
        </button>
      </form>
    </GlassCard>
  );
}
