import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: "#edf7ff",
          100: "#d6eaff",
          200: "#a6ceff",
          300: "#6aabff",
          400: "#378cff",
          500: "#0f6cff",
          600: "#0055e6",
          700: "#0043b4",
          800: "#003083",
          900: "#001d52"
        }
      }
    }
  },
  plugins: [],
};

export default config;
