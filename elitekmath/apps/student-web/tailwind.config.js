/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Primary Colors
        'elite-primary': '#0A2540',
        'elite-accent': '#FFD700',

        // Semantic Colors
        'elite-blue': '#4285F4',
        'elite-success': '#34A853',
        'elite-error': '#EA4335',
        'elite-warning': '#FBBC04',

        // Neutral Colors
        'elite-bg': {
          primary: '#FFFFFF',
          secondary: '#F8F9FA',
          tertiary: '#E9ECEF',
        },
        'elite-text': {
          primary: '#0A2540',
          secondary: '#6C757D',
          tertiary: '#ADB5BD',
          inverse: '#FFFFFF',
        },
        'elite-border': {
          light: '#E9ECEF',
          medium: '#DEE2E6',
          dark: '#CED4DA',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['Fira Code', 'Courier New', 'monospace'],
      },
      borderRadius: {
        '2xl': '1.5rem',
        '3xl': '2rem',
      },
      letterSpacing: {
        tighter: '-0.05em',
      },
      boxShadow: {
        'elite-sm': '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
        'elite-md': '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
        'elite-lg': '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
        'elite-xl': '0 20px 25px -5px rgba(0, 0, 0, 0.1)',
        'elite-2xl': '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
      },
    },
  },
  plugins: [],
}
