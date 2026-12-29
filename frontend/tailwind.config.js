// Tailwind CSS configuration with corporate blue design tokens and typography.
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}', './pages/**/*.tsx'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        display: ['Plus Jakarta Sans', 'Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        navy: {
          950: '#041426',
          900: '#071F38',
          800: '#102A4C',
          700: '#1B365D',
        },
        azure: {
          400: '#38B6FF',
          500: '#29D8FF',
        },
      },
      boxShadow: {
        'blue-card': '0 10px 30px -10px rgba(14, 165, 233, 0.14), 0 4px 12px -4px rgba(7, 31, 56, 0.06)',
      },
    },
  },
  plugins: [],
};
