import { useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useAuthStore } from './stores/authStore';

/**
 * 1. Khi đã viết xong Backend, hãy tạo file trong src/pages/...
 * 2. Bỏ comment các dòng import dưới đây.
 * 3. Thay thế các "Placeholder" trong Route bằng Component thực tế.
 */

// import Login from './pages/auth/Login';
// import Register from './pages/auth/Register';
// import Dashboard from './pages/user/Dashboard';
// import Profile from './pages/user/Profile';
// import Goals from './pages/user/Goals';
// import AdminDashboard from './pages/admin/AdminDashboard';

// Placeholder Components - Giúp app chạy được ngay mà không cần file thực tế
const Placeholder = ({ name }: { name: string }) => (
  <div className="p-8 flex flex-col items-center justify-center min-h-screen">
    <h1 className="text-2xl font-bold text-primary mb-4">{name}</h1>
    <p className="text-gray-600">Frontend đang tạm dừng để tập trung làm Backend...</p>
    <div className="mt-4 p-4 bg-gray-100 rounded border border-dashed border-gray-400">
      Check API: <code className="text-pink-500">GET /api/v1/...</code>
    </div>
  </div>
);

const queryClient = new QueryClient();

function App() {
  const { isAuthenticated, fetchUser, isLoading, user } = useAuthStore();

  useEffect(() => {
    fetchUser();
  }, [fetchUser]);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        {/* Đã sửa class border-primary theo chuẩn Tailwind v4 */}
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          {/* Public Routes */}
          <Route path="/login" element={<Placeholder name="Login Page" />} />
          <Route path="/register" element={<Placeholder name="Register Page" />} />

          {/* Protected Routes - Dựa trên logic AUTH từ Backend */}
          {isAuthenticated ? (
            <>
              <Route path="/" element={<Navigate to="/dashboard" />} />
              <Route path="/dashboard" element={<Placeholder name="Dashboard" />} />
              <Route path="/profile" element={<Placeholder name="User Profile" />} />
              <Route path="/goals" element={<Placeholder name="Nutrition Goals" />} />
              
              {/* Kiểm tra quyền Admin từ bảng USER */}
              {user?.is_admin && (
                <Route path="/admin" element={<Placeholder name="Admin Dashboard" />} />
              )}
            </>
          ) : (
            <Route path="*" element={<Navigate to="/login" />} />
          )}
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;