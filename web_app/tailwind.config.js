/** @type {import('tailwindcss').Config} */
export default {
    darkMode: 'class', // giao diện chỉ có chế độ sáng
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                // Bảng màu giao diện sáng: nền kem, xanh lá chủ đạo, cam/mật ong làm điểm nhấn
                cream: '#FDFBF7',
                honey: { DEFAULT: '#F59E0B', light: '#FEF3C7', dark: '#D97706' },
                warm: { DEFAULT: '#FB923C', light: '#FFEDD5' },
                // Màu cố định cho từng nhóm chất dinh dưỡng
                macro: { protein: '#3B82F6', carbs: '#F59E0B', fat: '#EC4899', water: '#06B6D4' },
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
                sans: ['"Be Vietnam Pro"', 'Inter', 'sans-serif'],
            },
            keyframes: {
                fadeIn: { from: { opacity: '0', transform: 'translateY(6px)' }, to: { opacity: '1', transform: 'none' } },
                pop: { '0%': { transform: 'scale(0.9)', opacity: '0' }, '60%': { transform: 'scale(1.05)' }, '100%': { transform: 'scale(1)', opacity: '1' } },
            },
            animation: {
                'spin-slow': 'spin 3s linear infinite',
                fadeIn: 'fadeIn 0.35s ease-out backwards',
                'fade-in': 'fadeIn 0.25s ease-out backwards',
                pop: 'pop 0.5s ease-out backwards',
            },
        },
    },
    plugins: [],
}