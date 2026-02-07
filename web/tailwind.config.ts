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
        page: "#f8f8f6",
        ink: "#10100e",
        muted: "#686864",
        accent: "#f0c94c",
        border: "#e4e4df"
      },
      boxShadow: {
        soft: "0 10px 30px rgba(16,16,14,0.06)"
      }
    }
  },
  plugins: [],
};

export default config;
