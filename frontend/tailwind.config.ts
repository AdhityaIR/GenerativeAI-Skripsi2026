import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#4361ee',
        'primary-dark': '#3a56d4',
        secondary: '#7209b7',
        accent: '#f72585',
        light: '#f8f9fa',
        dark: '#212529',
        gray: '#6c757d',
        'gray-light': '#e9ecef',
        success: '#4cc9f0',
        warning: '#ff9e00',
        danger: '#f72585',
        info: '#7209b7',
        background: '#f9f9ff',
        foreground: '#212529',
      },
      boxShadow: {
        card: '0 10px 30px rgba(0, 0, 0, 0.08)',
      },
      animation: {
        'fade-in': 'fadeIn 0.5s ease',
        'slide-in': 'slideIn 0.3s ease',
        'rotate-3d': 'rotate3d 20s infinite linear',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideIn: {
          '0%': { opacity: '0', transform: 'translateY(-10px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        rotate3d: {
          '0%': { transform: 'rotateY(0deg) rotateX(10deg)' },
          '100%': { transform: 'rotateY(360deg) rotateX(10deg)' },
        },
      },
    },
  },
  plugins: [],
};

export default config;