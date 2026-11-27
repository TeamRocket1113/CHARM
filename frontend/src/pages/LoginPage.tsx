import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { MeshBackground } from "../components/MeshBackground";
import { GlassCard } from "../components/GlassCard";
import { Logo } from "../components/Logo";
import { ApiError } from "../lib/api";

export function LoginPage() {
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const { login, signup } = useAuth();
  const navigate = useNavigate();

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      if (mode === "login") await login(email, password);
      else await signup(email, password);
      navigate("/overview");
    } catch (err) {
      setError(err instanceof ApiError ? String(err.message) : "Something went wrong.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center p-6">
      <MeshBackground />
      <GlassCard className="w-full max-w-md">
        <div className="mb-8 flex flex-col items-center text-center">
          <Logo size={64} />
          <p className="mt-3 text-sm" style={{ color: "var(--text-secondary)" }}>
            Care, Health &amp; AI-based Regimen Manager
          </p>
        </div>

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          <div>
            <label className="mb-1 block text-sm font-medium">Email</label>
            <input
              required
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
              style={{ borderColor: "var(--border-glass)" }}
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium">Password</label>
            <input
              required
              type="password"
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-xl border bg-transparent px-3 py-2 text-sm"
              style={{ borderColor: "var(--border-glass)" }}
            />
          </div>

          {error && <p className="text-sm" style={{ color: "var(--color-pulse)" }}>{error}</p>}

          <button
            type="submit"
            disabled={submitting}
            className="mt-2 rounded-full px-6 py-3 text-sm font-semibold text-white transition-opacity disabled:opacity-50"
            style={{ backgroundColor: "var(--color-pulse)" }}
          >
            {submitting ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}
          </button>
        </form>

        <button
          onClick={() => setMode((m) => (m === "login" ? "signup" : "login"))}
          className="mt-4 w-full text-center text-xs font-medium underline underline-offset-2"
          style={{ color: "var(--text-secondary)" }}
        >
          {mode === "login" ? "New here? Create an account" : "Already have an account? Sign in"}
        </button>

        <div
          className="mt-6 border-t pt-4 text-center text-[11px] leading-relaxed"
          style={{ borderColor: "var(--border-glass)", color: "var(--text-secondary)" }}
        >
          <p>© {new Date().getFullYear()} CHARM. Patented.</p>
          <p>
            Created by{" "}
            <a href="mailto:nishadayalan28@gmail.com" style={{ color: "var(--color-pulse)" }}>
              Nisha
            </a>{" "}
            &amp;{" "}
            <a href="mailto:saivishal1105@gmail.com" style={{ color: "var(--color-pulse)" }}>
              Sai Vishal
            </a>
          </p>
        </div>
      </GlassCard>
    </div>
  );
}
