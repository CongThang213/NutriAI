/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                // Màu nền admin (xám nhạt)
                admin: {
                    bg: '#f8fafc', // Slate 50
                    card: '#ffffff',
                    text: '#1e293b', // Slate 800
                    muted: '#64748b', // Slate 500
                    border: '#e2e8f0', // Slate 200
                },
                // Màu brand xanh lá (giống ảnh)
                primary: {
                    DEFAULT: '#10b981', // Emerald 500
                    hover: '#059669',
                    light: '#d1fae5', // Dùng cho background của badge
                },
            },
            fontFamily: {
                sans: ['Inter', 'sans-serif'],
            },
        },
    },
    plugins: [],
}