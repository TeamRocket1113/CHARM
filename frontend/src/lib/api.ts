// Typed API client for the CHARM backend. Base URL comes from the
// build-time VITE_API_URL env var (see .env.example) — no hardcoded host,
// so the same static bundle works against local dev or the deployed API.

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";
const TOKEN_KEY = "charm_token";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string | null): void {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

export class ApiError extends Error {
  status: number;
  detail: unknown;
  constructor(status: number, detail: unknown) {
    super(typeof detail === "string" ? detail : "Request failed");
    this.status = status;
    this.detail = detail;
  }
}

async function request<T>(
  path: string,
  options: RequestInit & { form?: Record<string, string> } = {},
): Promise<T> {
  const headers: Record<string, string> = { ...(options.headers as Record<string, string>) };
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  let body = options.body;
  if (options.form) {
    body = new URLSearchParams(options.form);
    headers["Content-Type"] = "application/x-www-form-urlencoded";
  } else if (body && !(body instanceof URLSearchParams)) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_URL}${path}`, { ...options, headers, body });
  if (!res.ok) {
    const detail = await res.json().catch(() => ({ detail: res.statusText }));
    throw new ApiError(res.status, detail.detail ?? detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

// ---------- Types ----------

export interface DailyTargets {
  bmr: number;
  tdee: number;
  target_calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
}

export interface RecipeOut {
  recipe_id: string;
  recipe_name: string;
  cuisine: string | null;
  food_type: string;
  meal_type: string;
  ingredients: string;
  allergens: string;
  is_gluten_free: boolean;
  is_lactose_free: boolean;
  preparation_time: number;
  preparation: string;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  sodium_mg: number;
  is_curated: boolean;
}

export interface ScoreComponent {
  label: string;
  weight_pct: number;
  raw_value: string;
  contribution_pct: number;
}

export interface PlannedRecipe {
  recipe: RecipeOut;
  total_score: number;
  components: ScoreComponent[];
}

export interface MealPlanOut {
  week_start_date: string;
  disclaimer: string;
  daily_targets: DailyTargets;
  days: Record<string, Record<string, PlannedRecipe>>;
}

export interface WorkoutExercise {
  name: string;
  sets: number;
  reps: string;
  intensity_note: string;
}

export interface WorkoutDay {
  day_name: string;
  focus: string;
  exercises: WorkoutExercise[];
}

export interface WorkoutPlanOut {
  week_start_date: string;
  disclaimer: string;
  goal: string;
  experience_level: string;
  days: Record<string, WorkoutDay>;
}

export interface HealthProfileIn {
  sex: "male" | "female";
  date_of_birth: string;
  height_cm: number;
  weight_kg: number;
  activity_level: "sedentary" | "light" | "moderate" | "active" | "very_active";
  goal: "weight_loss" | "muscle_gain" | "weight_gain" | "maintenance";
  experience_level: "beginner" | "intermediate" | "advanced";
  allergies: string[];
  medical_conditions: string[];
  diet_type: string | null;
  is_gluten_free_required: boolean;
  is_lactose_free_required: boolean;
  preferred_cuisines: string[];
}

export interface RecipeSubmissionStatusOut {
  id: number;
  recipe_id: string | null;
  status: "pending" | "valid" | "invalid" | "folded_into_retrain";
  validation_errors: { field: string; reason: string }[] | null;
  opted_in_to_sharing: boolean;
  retrain_batch_id: number | null;
  created_at: string;
}

// ---------- Auth ----------

export const AuthApi = {
  signup: (email: string, password: string) =>
    request<{ id: number; email: string }>("/auth/signup", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  login: async (email: string, password: string) => {
    const res = await request<{ access_token: string }>("/auth/login", {
      method: "POST",
      form: { username: email, password },
    });
    setToken(res.access_token);
    return res;
  },
  logout: () => setToken(null),
};

// ---------- Profile ----------

export const ProfileApi = {
  get: () => request<HealthProfileIn & { id: number }>("/profile"),
  upsert: (payload: HealthProfileIn) =>
    request<HealthProfileIn & { id: number }>("/profile", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
};

// ---------- Plans ----------

export const PlansApi = {
  getMealPlan: () => request<MealPlanOut>("/plans/meals/current"),
  regenerateMealPlan: () => request<MealPlanOut>("/plans/meals/generate", { method: "POST" }),
  getWorkoutPlan: () => request<WorkoutPlanOut>("/plans/workouts/current"),
  regenerateWorkoutPlan: (experienceLevel?: string) =>
    request<WorkoutPlanOut>(
      `/plans/workouts/generate${experienceLevel ? `?experience_level=${experienceLevel}` : ""}`,
      { method: "POST" },
    ),
};

// ---------- Recipes ----------

export const RecipesApi = {
  list: (mealType?: string) =>
    request<RecipeOut[]>(`/recipes${mealType ? `?meal_type=${mealType}` : ""}`),
  submit: (payload: Record<string, unknown>) =>
    request<RecipeSubmissionStatusOut>("/recipes", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  mySubmissions: () => request<RecipeSubmissionStatusOut[]>("/recipes/submissions"),
};
