/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#fff2f2", 100: "#ffe1e2", 200: "#ffc4c6", 300: "#f79a9e",
          400: "#e86b72", 500: "#c83b43", 600: "#a91f27", 700: "#891b22",
          800: "#6c1b20", 900: "#54191d",
        },
        dashboard: {
          red: "#a91f27",
          blue: "#168bbd",
          green: "#168b69",
          amber: "#e5a000",
          violet: "#793bc2",
          slate: "#435064",
        },
        gold: "#e5a000",
        ink: "#1d2939",
      },
      fontFamily: {
        sans: ["Inter", "Segoe UI", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 1px 3px rgba(25,39,58,.06), 0 1px 2px rgba(25,39,58,.04)",
        soft: "0 8px 28px rgba(25,39,58,.12)",
      },
    },
  },
  plugins: [],
};
