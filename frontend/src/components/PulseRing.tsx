import type { ReactNode } from "react";

// CHARM's signature motif: a heartbeat-style expanding ring, evoking a
// vital-sign pulse. Used sparingly (spec §10) — the dashboard's calorie
// hero, the app mark, and a plan-generation success moment. Not a
// decoration applied everywhere.
interface PulseRingProps {
  children: ReactNode;
  color?: string;
  size?: number;
  active?: boolean;
}

export function PulseRing({ children, color = "var(--color-pulse)", size = 120, active = true }: PulseRingProps) {
  return (
    <div
      className="relative flex items-center justify-center"
      style={{ width: size, height: size }}
    >
      {active && (
        <>
          <span
            className="pulse-ring-wave absolute inset-0 rounded-full"
            style={{ border: `2px solid ${color}`, animation: "pulse-ring-expand 2.6s ease-out infinite" }}
          />
          <span
            className="pulse-ring-wave absolute inset-0 rounded-full"
            style={{
              border: `2px solid ${color}`,
              animation: "pulse-ring-expand 2.6s ease-out infinite",
              animationDelay: "1.3s",
            }}
          />
        </>
      )}
      <div className="relative z-10 flex items-center justify-center">{children}</div>
    </div>
  );
}
