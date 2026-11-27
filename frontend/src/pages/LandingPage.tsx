import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { MeshBackground } from "../components/MeshBackground";
import { GlassCard } from "../components/GlassCard";
import { Logo } from "../components/Logo";
import { ThemeToggle } from "../components/ThemeToggle";

const PROBLEM_POINTS = [
    {
        title: "Lifestyle diseases are rising fast",
        body: "Obesity, diabetes, PCOS, and cardiovascular disorders are increasingly driven by sedentary habits, poor diet choices, and unstructured physical activity.",
    },
    {
        title: "Generic advice doesn't hold up",
        body: "Most people rely on generic diet charts, online tips, or basic calorie-counting apps that ignore their unique health conditions, food preferences, and daily routines leading to low effectiveness and poor long-term adherence.",
    },
];

const INPUT_TAGS = [
    "Age & gender", "Height & weight", "Activity level", "Weight goals",
    "Diet type (veg / non-veg / vegan)", "Allergies", "Medical conditions",
];

const SCORING_FACTORS = [
    { label: "Calorie fit", weight: "30%" },
    { label: "Macronutrient ratios", weight: "25%" },
    { label: "Health-condition compatibility", weight: "35%" },
    { label: "Variety & preference", weight: "10%" },
];

const FEATURES = [
    {
        title: "Personalized, not generic",
        body: "Every plan is generated from your own profile goals, diet type, allergies, and medical conditions not a one-size-fits-all chart.",
    },
    {
        title: "Explainable recommendations",
        body: "Every recipe comes with a visible score breakdown, so you see exactly why it was chosen instead of trusting a black box.",
    },
    {
        title: "Grounded in nutritional science",
        body: "BMR/TDEE calculations, macronutrient distribution, and dietary suitability filters translate raw health data into structured, balanced regimens.",
    },
    {
        title: "Built for daily use",
        body: "A responsive interface with glassmorphism, dark and light themes, and subtle animation — designed to encourage regular use and habit formation.",
    },
];

export function LandingPage() {
    const { isAuthenticated } = useAuth();

    return (
        <div className="relative min-h-screen">
            <MeshBackground />

            <header className="flex items-center justify-between px-6 py-6 md:px-12">
                <Logo size={40} showWordmark={false} />
                <div className="flex items-center gap-3">
                    <ThemeToggle />
                    <Link
                        to={isAuthenticated ? "/overview" : "/login"}
                        className="rounded-full px-5 py-2.5 text-sm font-semibold text-white transition-opacity hover:opacity-90"
                        style={{ backgroundColor: "var(--color-pulse)" }}
                    >
                        {isAuthenticated ? "Go to dashboard" : "Sign in"}
                    </Link>
                </div>
            </header>

            <section className="mx-auto flex max-w-4xl flex-col items-center px-6 pb-20 pt-10 text-center md:pt-16">
                <Logo size={96} showWordmark={false} />
                <h1 className="font-display mt-6 text-4xl font-bold leading-tight md:text-5xl">
                    Care, Health &amp; AI-based Regimen Manager
                </h1>
                <p className="mt-5 max-w-2xl text-base leading-relaxed md:text-lg" style={{ color: "var(--text-secondary)" }}>
                    CHARM is a personalized diet, nutrition, and fitness recommendation system that generates
                    dynamic, goal-oriented meal and workout plans built around who you actually are not a
                    generic chart built for someone else.
                </p>
                <div className="mt-8 flex flex-wrap justify-center gap-3">
                    <Link
                        to={isAuthenticated ? "/overview" : "/login"}
                        className="rounded-full px-7 py-3.5 text-sm font-semibold text-white transition-opacity hover:opacity-90"
                        style={{ backgroundColor: "var(--color-pulse)" }}
                    >
                        {isAuthenticated ? "Go to your dashboard" : "Get started"}
                    </Link>

                    <a
                        href="#how-it-works"
                        className="rounded-full px-7 py-3.5 text-sm font-semibold transition-colors"
                        style={{ border: "1px solid var(--border-glass)", color: "var(--text-primary)" }}
                    >
                        See how it works
                    </a>
                </div>
            </section>

            <section className="mx-auto max-w-5xl px-6 pb-20">
                <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
                    {PROBLEM_POINTS.map((p) => (
                        <GlassCard key={p.title} style={{ borderLeft: "3px solid var(--color-pulse)" }}>
                            <h3 className="font-display text-lg font-semibold">{p.title}</h3>
                            <p className="mt-2 text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                                {p.body}
                            </p>
                        </GlassCard>
                    ))}
                </div>
            </section>

            <section className="mx-auto max-w-5xl px-6 pb-20">
                <GlassCard>
                    <h2 className="font-display text-2xl font-semibold">What CHARM does</h2>
                    <p className="mt-3 text-sm leading-relaxed md:text-base" style={{ color: "var(--text-secondary)" }}>
                        CHARM collects user-specific inputs and processes them through an AI-driven recommendation
                        engine to produce a structured, balanced weekly meal and workout regimen adaptive to your
                        goals, not just your calorie count.
                    </p>
                    <div className="mt-5 flex flex-wrap gap-2">
                        {INPUT_TAGS.map((tag) => (
                            <span
                                key={tag}
                                className="rounded-full px-3 py-1.5 text-xs font-medium"
                                style={{ backgroundColor: "var(--bg-panel-solid)", border: "1px solid var(--border-glass)" }}
                            >
                                {tag}
                            </span>
                        ))}
                    </div>
                </GlassCard>
            </section>

            <section id="how-it-works" className="mx-auto max-w-5xl px-6 pb-20 scroll-mt-20">
                <h2 className="font-display mb-5 text-center text-2xl font-semibold">How the recommendation engine works</h2>
                <GlassCard>
                    <p className="text-sm leading-relaxed md:text-base" style={{ color: "var(--text-secondary)" }}>
                        Every candidate recipe is evaluated by a multi-factor scoring model before being ranked and
                        selected combining BMR/TDEE calculations and macronutrient distribution with a trained
                        health-suitability model, so the result is both personalized and explainable.
                    </p>
                    <div className="mt-6 flex flex-col gap-3">
                        {SCORING_FACTORS.map((f) => (
                            <div key={f.label} className="flex items-center gap-4">
                                <div className="w-40 shrink-0 text-sm font-medium">{f.label}</div>
                                <div className="h-2 flex-1 overflow-hidden rounded-full" style={{ backgroundColor: "var(--bg-panel-solid)" }}>
                                    <div
                                        className="h-full rounded-full"
                                        style={{ width: f.weight, backgroundColor: "var(--color-pulse)" }}
                                    />
                                </div>
                                <div className="font-data w-12 shrink-0 text-right text-sm">{f.weight}</div>
                            </div>
                        ))}
                    </div>
                    <p className="mt-6 text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                        Built on a FastAPI Python backend with Pandas-driven data processing and a custom nutrient
                        scoring algorithm, delivered through a responsive React.js frontend for real-time
                        recommendations.
                    </p>
                </GlassCard>
            </section>

            <section className="mx-auto max-w-5xl px-6 pb-20">
                <h2 className="font-display mb-5 text-center text-2xl font-semibold">Why CHARM is different</h2>
                <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
                    {FEATURES.map((f) => (
                        <GlassCard key={f.title}>
                            <h3 className="font-display text-base font-semibold">{f.title}</h3>
                            <p className="mt-2 text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                                {f.body}
                            </p>
                        </GlassCard>
                    ))}
                </div>
            </section>

            <section className="mx-auto max-w-3xl px-6 pb-20 text-center">
                <p className="text-base leading-relaxed md:text-lg" style={{ color: "var(--text-secondary)" }}>
                    CHARM aims to bridge the gap between clinical nutrition knowledge and everyday decision-making
                    making personalized health guidance accessible, adaptive, and explainable to everyday users
                    without expert supervision, in support of preventive healthcare and sustainable lifestyle change.
                </p>
            </section>

            <footer className="mx-auto max-w-5xl px-6 pb-12">
                <GlassCard className="text-center">
                    <p className="text-xs leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                        CHARM provides general nutrition information and is not a substitute for advice from a
                        licensed physician or registered dietitian. Do not use this to manage a diagnosed medical
                        condition without clinician oversight.
                    </p>
                    <div className="mt-4 border-t pt-4 text-xs" style={{ borderColor: "var(--border-glass)", color: "var(--text-secondary)" }}>
                        <p>© {new Date().getFullYear()} CHARM. Patented.</p>
                        <p className="mt-1">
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
            </footer>
        </div>
    );
}