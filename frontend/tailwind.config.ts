import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{js,ts,jsx,tsx}", "./components/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#172026",
        mist: "#eef3f5",
        pine: "#1d5f54",
        coral: "#d95f45"
      }
    },
  },
  plugins: [],
};

export default config;
