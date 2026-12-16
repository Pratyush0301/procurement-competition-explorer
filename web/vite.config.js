import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In development the API runs on port 8000; "/api/x" is forwarded to it as "/x".
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { "/api": { target: "http://localhost:8000", rewrite: (p) => p.replace(/^\/api/, "") } },
  },
});
