// Healthtech background: dot-grid data surface, theme-swapped runner
// illustration anchored to the bottom, two slow-drifting accent glows,
// and a handful of small "firefly" data-pulse dots rising and fading.
// All motion respects prefers-reduced-motion (see globals.css).

const DOT_POSITIONS = [
  { left: "8%", bottom: "20%", delay: "0s" },
  { left: "22%", bottom: "55%", delay: "1.6s" },
  { left: "41%", bottom: "12%", delay: "3.1s" },
  { left: "63%", bottom: "40%", delay: "0.8s" },
  { left: "78%", bottom: "65%", delay: "4.4s" },
  { left: "91%", bottom: "28%", delay: "2.3s" },
];

export function MeshBackground() {
  return (
    <div className="mesh-background" aria-hidden="true">
      <div className="dot-grid" />
      <div className="bg-illustration" />
      <div className="bg-illustration-fade" />
      <div className="bg-glow bg-glow--a" />
      <div className="bg-glow bg-glow--b" />

      {DOT_POSITIONS.map((dot, i) => (
        <span
          key={i}
          className="data-pulse-dot"
          style={{ left: dot.left, bottom: dot.bottom, animationDelay: dot.delay }}
        />
      ))}

      <div className="bg-vignette" />
    </div>
  );
}