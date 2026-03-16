/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                // Định nghĩa bộ màu Dark Mode (Xanh đen đậm)
                dark: {
                    900: '#0f172a', // Nền chính (tối nhất)
                    800: '#1e293b', // Nền card (sáng hơn chút)
                    700: '#334155', // Viền (Border)
                    600: '#475569', // Text phụ
                },
                // Định nghĩa màu chủ đạo (Xanh lá Neon)
                primary: {
                    DEFAULT: '#10b981', // Màu chính (Emerald 500)
                    hover: '#059669', // Khi hover
                },
                // Các màu phụ trợ khác
                secondary: '#3b82f6', // Xanh dương
                accent: '#8b5cf6', // Tím
            },
            fontFamily: {
                // Thêm font chữ đẹp (nếu muốn giống hệt ảnh)
                sans: ['Inter', 'sans-serif'],
            },
            animation: {
                'spin-slow': 'spin 3s linear infinite',
            }
        },
    },
    plugins: [],
}