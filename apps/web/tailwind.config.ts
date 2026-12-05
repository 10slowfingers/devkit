import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "var(--bg)",
        surface: "var(--surface)",
        "surface-elevated": "var(--surface-2)",
        subtle: "var(--border)",
        primary: "var(--text)",
        muted: "var(--text-muted)",
        accent: "var(--accent)",
        "status-success": "var(--success)",
        "status-warning": "var(--warning)",
        "status-danger": "var(--danger)",
        "status-info": "var(--info)",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      borderRadius: {
        sm: "6px",
        md: "10px",
        lg: "16px",
      },
    },
  },
  plugins: [],
};

export default config;
