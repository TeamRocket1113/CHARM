import { useEffect, useState } from "react";
import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { Logo } from "./Logo";
import { getAvatar } from "../lib/avatar";

const NAV_ITEMS = [
  { to: "/overview", label: "Overview", icon: "◈" },
  { to: "/meals", label: "Meal plan", icon: "◐" },
  { to: "/workouts", label: "Workout plan", icon: "◆" },
  { to: "/recipes", label: "My recipes", icon: "◇" },
];

export function Sidebar() {
  const { logout } = useAuth();
  const [avatarUrl, setAvatarUrl] = useState<string | null>(getAvatar());
  const [aboutOpen, setAboutOpen] = useState(false);

  useEffect(() => {
    const sync = () => setAvatarUrl(getAvatar());
    window.addEventListener("charm:avatar-changed", sync);
    return () => window.removeEventListener("charm:avatar-changed", sync);
  }, []);

  return (
    <aside className="glass-panel flex h-full w-64 flex-col justify-between p-6">
      <div>
        <div className="mb-6">
          <Logo size={36} />
        </div>
        <div className="nav-divider" />

        <nav className="flex flex-col gap-1">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `nav-item flex items-center gap-3 rounded-lg py-2.5 text-sm font-medium transition-colors ${isActive ? "nav-item--active" : ""
                }`
              }
              style={({ isActive }) => ({
                backgroundColor: isActive ? "color-mix(in srgb, var(--color-pulse) 12%, transparent)" : "transparent",
                color: isActive ? "var(--text-primary)" : "var(--text-secondary)",
              })}
            >
              <span aria-hidden="true" style={{ color: "var(--color-pulse)" }}>
                {item.icon}
              </span>
              {item.label}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="flex flex-col gap-3">
        <NavLink to="/profile" className="profile-card flex items-center gap-3 p-2.5">
          <div
            className="h-9 w-9 shrink-0 overflow-hidden rounded-full"
            style={{ border: "1px solid var(--border-glass)" }}
          >
            {avatarUrl ? (
              <img src={avatarUrl} alt="Your profile" className="h-full w-full object-cover" />
            ) : (
              <div
                className="flex h-full w-full items-center justify-center text-xs"
                style={{ color: "var(--text-secondary)", backgroundColor: "var(--bg-panel)" }}
              >
                ?
              </div>
            )}
          </div>
          <div className="flex flex-1 flex-col leading-tight">
            <span className="text-xs font-semibold">Edit profile</span>
            <span className="text-[11px]" style={{ color: "var(--text-secondary)" }}>
              Update goals, diet &amp; photo
            </span>
          </div>
          <span aria-hidden="true" style={{ color: "var(--text-secondary)" }}>
            ›
          </span>
        </NavLink>

        <button
          onClick={logout}
          className="rounded-lg px-2.5 py-2 text-left text-sm font-medium transition-colors hover:bg-black/5"
          style={{ color: "var(--text-secondary)" }}
        >
          Sign out
        </button>

        <div className="sidebar-footer">
          <button
            onClick={() => setAboutOpen((v) => !v)}
            className="text-[11px] font-medium"
            style={{ color: "var(--text-secondary)" }}
          >
            {aboutOpen ? "Hide" : "About & legal"} {aboutOpen ? "▾" : "▸"}
          </button>

          {aboutOpen && (
            <div className="mt-2 flex flex-col gap-1 text-[11px] leading-relaxed" style={{ color: "var(--text-secondary)" }}>
              <p>© {new Date().getFullYear()} CHARM. Patent Pending.</p>
              <p>Created by Nisha &amp; Sai Vishal.</p>
              <p>
                <a href="mailto:nishadayalan28@gmail.com">Nisha</a> ·{" "}
                <a href="mailto:saivishal1105@gmail.com">Sai Vishal</a>
              </p>
            </div>
          )}
        </div>
      </div>
    </aside>
  );
}