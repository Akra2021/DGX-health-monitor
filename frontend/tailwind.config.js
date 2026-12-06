/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        dgx: {
          healthy: '#22c55e',
          degraded: '#eab308',
          critical: '#ef4444',
          unknown: '#6b7280',
        },
      },
    },
  },
  plugins: [],
}
