import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// The Go binary embeds dist (web.go). During development, aim -dev-server
// proxies to the dev server this config starts.
export default defineConfig({
  plugins: [react()],
  build: { outDir: "dist", emptyOutDir: true },
});
