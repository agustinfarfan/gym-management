/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#fcffeb',
          100: '#f8ffcc',
          200: '#f2ff9e',
          300: '#e9ff66',
          400: '#e1ff33',
          500: '#d6ff00', // Tu color base original
          600: '#b3d600',
          700: '#8ca600',
          800: '#697d00',
          900: '#485700',
        },
        surface: {
          50: '#fdfdf9', // Blanco casi puro, levísimo toque cálido
          100: '#f7f9f0', // Gris hiper claro verdoso
          200: '#e8ece0', // Gris claro verdoso (bordes)
          700: '#3a4033', // Gris oscuro verdoso (bordes en dark mode)
          800: '#262b1f', // Gris muy oscuro verdoso (tarjetas en dark mode)
          900: '#151a0d', // Casi negro con alma de verde lima (fondo dark mode)
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
