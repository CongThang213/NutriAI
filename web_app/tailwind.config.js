/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                // Dark theme colors used by user client
                dark: {
                    900: '#0f172a',
                    800: '#1e293b',
                    700: '#334155',
                    600: '#475569',
                },
                // Admin background colors
                admin: {
                    bg: '#f8fafc',
                    card: '#ffffff',
                    text: '#1e293b',
                    muted: '#64748b',
                    border: '#e2e8f0',
                },
                // Brand primary green
                primary: {
                    DEFAULT: '#10b981',
                    hover: '#059669',
                    light: '#d1fae5',
                },
                secondary: '#3b82f6',
                accent: '#8b5cf6',
            },
            fontFamily: {
                sans: ['Inter', 'sans-serif'],
            },
            animation: {
                'spin-slow': 'spin 3s linear infinite',
            },
        },
    },
    plugins: [],
}