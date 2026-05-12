/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./app/presentation/templates/**/*.html",
    "./app/static/js/**/*.js",
  ],
  theme: {
    extend: {
      colors: {
        primary: "#4F7878",
        "primary-light": "#234C4C",
        "accent-green": "#22c55e",
        "accent-green-light": "#4ade80",
        "neutral-light": "#f8f9fa",
        "neutral-dark": "#1f2937",
        "border-light": "#e5e7eb",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
