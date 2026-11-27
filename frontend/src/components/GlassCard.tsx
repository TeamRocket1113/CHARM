import type { HTMLAttributes, ReactNode } from "react";

interface GlassCardProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode;
  solid?: boolean;
}

export function GlassCard({ children, solid = false, className = "", ...rest }: GlassCardProps) {
  return (
    <div className={`${solid ? "glass-panel-solid" : "glass-panel"} p-6 ${className}`} {...rest}>
      {children}
    </div>
  );
}
