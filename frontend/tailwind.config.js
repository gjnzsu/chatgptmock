/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        shell: "#f7f7f4",
        ink: "#202123",
        muted: "#6b6c6f",
        sidebar: "#f1f1ee",
      },
    },
  },
  plugins: [],
};
