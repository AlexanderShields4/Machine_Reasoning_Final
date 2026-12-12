import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  // Play mode talks to the Python game server (server/server.py at the repo root).
  // Set TSURO_SERVER to use a server on another address.
  server: { proxy: { "/api": process.env.TSURO_SERVER ?? "http://127.0.0.1:8765" } },
  test: { environment: "node" },
});
