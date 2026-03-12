/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: '#06142B',
        panel: '#0A1F3D',
        panelHover: '#0d284f',
        card: '#0F2A4F',
        accentCyan: '#00E5FF',
        accentTeal: '#00D1B2',
        textPrimary: '#E6F7FF',
        textSecondary: '#9CC7E6'
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
