/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        cyber: {
          dark: "#0f172a",
          panel: "rgba(30, 41, 59, 0.7)",
          neon: "#38bdf8",
          risk: {
            low: "#22c55e",
            medium: "#eab308",
            high: "#ef4444",
            critical: "#7f1d1d"
          }
        }
      },
      backdropBlur: {
        xs: '2px',
      },
      animation: {
        'spin-slow': 'spin 3s linear infinite',
      }
    },
  },
  plugins: [],
}
