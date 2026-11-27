import type { ReactNode } from "react";
import { MeshBackground } from "./MeshBackground";
import { Sidebar } from "./Sidebar";
import { ThemeToggle } from "./ThemeToggle";

export function DashboardLayout({ children, title, subtitle }: { children: ReactNode; title: string; subtitle?: string }) {
  return (
    <div className="flex min-h-screen gap-6 p-6">
      <MeshBackground />
      <Sidebar />
      <main className="flex-1">
        <header className="mb-6 flex items-start justify-between">
          <div>
            <h1 className="font-display text-2xl font-semibold">{title}</h1>
            {subtitle && (
              <p className="mt-1 text-sm" style={{ color: "var(--text-secondary)" }}>
                {subtitle}
              </p>
            )}
          </div>
          <ThemeToggle />
        </header>
        {children}
      </main>
    </div>
  );
}
