import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// Static Vite bundle, no SSR — deployed as an SPA on Vercel.
// API base URL is injected at build time via VITE_API_URL.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    outDir: "dist",
  },
});
