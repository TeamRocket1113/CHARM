import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { DashboardLayout } from "../components/DashboardLayout";
import { GlassCard } from "../components/GlassCard";
import { AvatarUpload } from "../components/AvatarUpload";
import { ProfileApi, PlansApi, type HealthProfileIn } from "../lib/api";

const DISCLAIMER =
  "CHARM provides general nutrition information and is not a substitute for advice from a licensed physician or registered dietitian. Do not use this to manage a diagnosed medical condition without clinician oversight.";

const CONDITION_OPTIONS = ["diabetes", "thyroid", "iron_deficiency", "heart_health", "bp_management"];
const ALLERGY_OPTIONS = ["Nuts", "Dairy", "Gluten", "Shellfish", "Fish", "Egg", "Soy"];

const DEFAULT_FORM: HealthProfileIn = {
  sex: "female",
  date_of_birth: "1995-01-01",
  height_cm: 165,
  weight_kg: 65,
  activity_level: "moderate",
  goal: "maintenance",
  experience_level: "beginner",
  allergies: [],
  medical_conditions: [],
  diet_type: null,
  is_gluten_free_required: false,
  is_lactose_free_required: false,
  preferred_cuisines: [],
};

export function ProfileSetupPage() {
  const [form, setForm] = useState<HealthProfileIn>(DEFAULT_FORM);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [cuisineInput, setCuisineInput] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    ProfileApi.get()
      .then((p) => setForm(p))
      .catch(() => {
        /* no profile yet — use defaults */
      });
  }, []);

  function toggle(list: string[], value: string): string[] {
    return list.includes(value) ? list.filter((v) => v !== value) : [...list, value];
  }

  function addCuisine() {
    const value = cuisineInput.trim();
    if (value && !form.preferred_cuisines.includes(value)) {
      setForm({ ...form, preferred_cuisines: [...form.preferred_cuisines, value] });
    }
    setCuisineInput("");
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await ProfileApi.upsert(form);
      // Profile changed — the backend already invalidated this week's
      // stored plans, so force a fresh generation now rather than letting
      // the next page silently rebuild it on the person's behalf.
      await Promise.all([PlansApi.regenerateMealPlan(), PlansApi.regenerateWorkoutPlan()]);
      navigate("/overview");
    } catch {
      setError("Couldn't save your profile — please check the values and try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <DashboardLayout title="Health profile" subtitle="This drives every meal and workout suggestion CHARM makes for you.">
      <GlassCard className="mb-6" style={{ borderLeft: "3px solid var(--color-pulse)" }}>
        <p className="text-sm" style={{ color: "var(--text-secondary)" }}>{DISCLAIMER}</p>
      </GlassCard>

      <GlassCard>
        <div className="mb-6">
          <AvatarUpload />
        </div>
        <form onSubmit={handleSubmit} className="flex flex-col gap-6">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="mb-1 block text-sm font-medium">Sex</label>
              <select
                value={form.sex}
                onChange={(e) => setForm({ ...form, sex: e.target.value as HealthProfileIn["sex"] })}
                className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              >
                <option value="female">Female</option>
                <option value="male">Male</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">Date of birth</label>
              <input
                type="date"
                value={form.date_of_birth}
                onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })}
                className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="mb-1 block text-sm font-medium">Height (cm)</label>
              <input
                type="number"
                value={form.height_cm}
                onChange={(e) => setForm({ ...form, height_cm: Number(e.target.value) })}
                className="font-data w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              />
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">Weight (kg)</label>
              <input
                type="number"
                value={form.weight_kg}
                onChange={(e) => setForm({ ...form, weight_kg: Number(e.target.value) })}
                className="font-data w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="mb-1 block text-sm font-medium">Activity level</label>
              <select
                value={form.activity_level}
                onChange={(e) => setForm({ ...form, activity_level: e.target.value as HealthProfileIn["activity_level"] })}
                className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              >
                <option value="sedentary">Sedentary</option>
                <option value="light">Light</option>
                <option value="moderate">Moderate</option>
                <option value="active">Active</option>
                <option value="very_active">Very active</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">Goal</label>
              <select
                value={form.goal}
                onChange={(e) => setForm({ ...form, goal: e.target.value as HealthProfileIn["goal"] })}
                className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              >
                <option value="weight_loss">Weight loss</option>
                <option value="muscle_gain">Muscle gain</option>
                <option value="weight_gain">Weight gain</option>
                <option value="maintenance">Maintenance</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="mb-1 block text-sm font-medium">Experience level</label>
              <select
                value={form.experience_level}
                onChange={(e) => setForm({ ...form, experience_level: e.target.value as HealthProfileIn["experience_level"] })}
                className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              >
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">Diet type</label>
              <select
                value={form.diet_type ?? ""}
                onChange={(e) => setForm({ ...form, diet_type: e.target.value || null })}
                className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              >
                <option value="">No restriction</option>
                <option value="Vegetarian">Vegetarian</option>
                <option value="Vegan">Vegan</option>
              </select>
            </div>
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium">Preferred cuisines (optional)</label>
            <div className="mb-2 flex flex-wrap gap-2">
              {form.preferred_cuisines.map((c) => (
                <span
                  key={c}
                  className="flex items-center gap-1 rounded-full px-3 py-1.5 text-xs font-medium"
                  style={{ backgroundColor: "var(--color-pulse)", color: "#fff" }}
                >
                  {c}
                  <button
                    type="button"
                    onClick={() => setForm({ ...form, preferred_cuisines: form.preferred_cuisines.filter((x) => x !== c) })}
                    aria-label={`Remove ${c}`}
                  >
                    ×
                  </button>
                </span>
              ))}
            </div>
            <div className="flex gap-2">
              <input
                value={cuisineInput}
                onChange={(e) => setCuisineInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") {
                    e.preventDefault();
                    addCuisine();
                  }
                }}
                placeholder="e.g. Italian, Thai, Mexican"
                className="flex-1 rounded-xl border bg-transparent px-3 py-2 text-sm"
                style={{ borderColor: "var(--border-glass)" }}
              />
              <button
                type="button"
                onClick={addCuisine}
                className="rounded-xl px-4 py-2 text-sm font-medium"
                style={{ border: "1px solid var(--border-glass)" }}
              >
                Add
              </button>
            </div>
            <p className="mt-1 text-xs" style={{ color: "var(--text-secondary)" }}>
              Nudges recipe selection toward these cuisines — never excludes others.
            </p>
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium">Allergies</label>
            <div className="flex flex-wrap gap-2">
              {ALLERGY_OPTIONS.map((a) => (
                <button
                  type="button"
                  key={a}
                  onClick={() => setForm({ ...form, allergies: toggle(form.allergies, a) })}
                  className="rounded-full px-3 py-1.5 text-xs font-medium"
                  style={{
                    backgroundColor: form.allergies.includes(a) ? "var(--color-pulse)" : "transparent",
                    color: form.allergies.includes(a) ? "#fff" : "var(--text-primary)",
                    border: `1px solid ${form.allergies.includes(a) ? "var(--color-pulse)" : "var(--border-glass)"}`,
                  }}
                >
                  {a}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium">Medical conditions (optional)</label>
            <div className="flex flex-wrap gap-2">
              {CONDITION_OPTIONS.map((c) => (
                <button
                  type="button"
                  key={c}
                  onClick={() => setForm({ ...form, medical_conditions: toggle(form.medical_conditions, c) })}
                  className="rounded-full px-3 py-1.5 text-xs font-medium"
                  style={{
                    backgroundColor: form.medical_conditions.includes(c) ? "var(--color-violet)" : "transparent",
                    color: form.medical_conditions.includes(c) ? "#fff" : "var(--text-primary)",
                    border: `1px solid ${form.medical_conditions.includes(c) ? "var(--color-violet)" : "var(--border-glass)"}`,
                  }}
                >
                  {c.replace(/_/g, " ")}
                </button>
              ))}
            </div>
          </div>

          <div className="flex gap-6">
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={form.is_gluten_free_required}
                onChange={(e) => setForm({ ...form, is_gluten_free_required: e.target.checked })}
              />
              Gluten-free required
            </label>
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={form.is_lactose_free_required}
                onChange={(e) => setForm({ ...form, is_lactose_free_required: e.target.checked })}
              />
              Lactose-free required
            </label>
          </div>

          {error && <p className="text-sm" style={{ color: "var(--color-pulse)" }}>{error}</p>}

          <button
            type="submit"
            disabled={submitting}
            className="rounded-full px-6 py-3 text-sm font-semibold text-white transition-opacity disabled:opacity-50"
            style={{ backgroundColor: "var(--color-pulse)" }}
          >
            {submitting ? "Saving…" : "Save profile"}
          </button>
        </form>
      </GlassCard>
    </DashboardLayout>
  );
}
