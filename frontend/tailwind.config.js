/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#f2f7f3", 100: "#e5eee7", 200: "#ccddd0", 300: "#abc7b2",
          400: "#83aa90", 500: "#659276", 600: "#4d795f", 700: "#3b624d",
          800: "#2e4f3e", 900: "#203c30",
        },
        gold: "#c99b52",
        ink: "#18352b",
      },
      fontFamily: {
        sans: ["Inter", "Segoe UI", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 3px rgba(16,24,40,.06), 0 1px 2px rgba(16,24,40,.04)",
        soft: "0 4px 20px rgba(16,24,40,.08)",
      },
    },
  },
  plugins: [],
};
