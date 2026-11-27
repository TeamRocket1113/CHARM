import { useTheme } from "../context/ThemeContext";

export function ThemeToggle() {
  const { theme, toggleTheme } = useTheme();
  const isDark = theme === "dark";

  return (
    <button
      onClick={toggleTheme}
      aria-label={isDark ? "Switch to light mode" : "Switch to dark mode"}
      className="glass-panel flex h-10 w-10 items-center justify-center rounded-full text-lg transition-transform hover:scale-105 focus-visible:outline-2 focus-visible:outline-offset-2"
      style={{ outlineColor: "var(--color-pulse)" }}
    >
      {isDark ? "☾" : "☀"}
    </button>
  );
}
