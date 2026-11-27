import { useCallback, useEffect, useState } from "react";
import { PlansApi, type MealPlanOut, type WorkoutPlanOut } from "../lib/api";

export function useMealPlan() {
  const [plan, setPlan] = useState<MealPlanOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setPlan(await PlansApi.getMealPlan());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load meal plan");
    } finally {
      setLoading(false);
    }
  }, []);

  const regenerate = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setPlan(await PlansApi.regenerateMealPlan());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to regenerate meal plan");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return { plan, loading, error, regenerate };
}

export function useWorkoutPlan() {
  const [plan, setPlan] = useState<WorkoutPlanOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      setPlan(await PlansApi.getWorkoutPlan());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load workout plan");
    } finally {
      setLoading(false);
    }
  }, []);

  const regenerate = useCallback(async (experienceLevel?: string) => {
    setLoading(true);
    setError(null);
    try {
      setPlan(await PlansApi.regenerateWorkoutPlan(experienceLevel));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to regenerate workout plan");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return { plan, loading, error, regenerate };
}
