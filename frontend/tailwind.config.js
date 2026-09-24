/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        tlnavy: "#0a1524",
        tlpanel: "#0d1a2b",
        tlpanel2: "#0f2036",
        tlborder: "#1d3550",
        tlcyan: "#38bdf8",
        tlcyanb: "#22d3ee",
        crit: "#ef4444",
        high: "#f59e0b",
        med: "#eab308",
        low: "#22c55e",
      },
      boxShadow: {
        glow: "0 0 20px rgba(56,189,248,0.15)",
      },
    },
  },
  plugins: [],
};
