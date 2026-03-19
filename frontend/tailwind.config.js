/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        maroon: {
          600: "#800000",
          700: "#5a0000",
        },
        gold: "#c8972a",
      },
    },
  },
  plugins: [],
};
