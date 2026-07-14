export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"]
      },
      colors: {
        ink: "#05060a",
        panel: "#0b0f18",
        surface: "#0f1725",
        line: "#1b2433",
        mint: "#4cc3ff", // electric blue accent
        aqua: "#7dd3fc", // soft accent glow
        ember: "#f59e0b" // warm highlight for warnings
      }
    }
  },
  plugins: []
}
