import { BrowserRouter as Router, Routes, Route, useLocation, Navigate } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import FullScreenLoader from './components/FullScreenLoader';
import RequireAuth from './components/RequireAuth';
import DashboardPage from './pages/DashboardPage';
import AppLayout from './layouts/AppLayout';
import PlanPage from './pages/PlanPage';
import StatsPage from './pages/StatsPage';
import ProfilePage from './pages/ProfilePage';
import SettingsPage from './pages/SettingsPage';
import FoodsPage from './pages/FoodsPage';
import FoodDetailPage from './pages/FoodDetailPage';
import RecipesPage from './pages/RecipesPage';
import RecipeDetailPage from './pages/RecipeDetailPage';
import GoalsPage from './pages/GoalsPage';
import AiPage from './pages/AiPage';
import ChatPage from './pages/ChatPage';
import FoodLogPage from './pages/FoodLogPage';
import ShoppingListPage from './pages/ShoppingListPage';
import AdminLayout from './layouts/admin/AdminLayout';
import { AuthProvider } from './contexts/AuthProvider';
import { useAuth } from './contexts/useAuth';

// Auth Pages
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import ForgotPasswordPage from './pages/ForgotPasswordPage';
import OTPVerificationPage from './pages/OTPVerificationPage';
import ResetPasswordPage from './pages/ResetPasswordPage';
import SuccessPage from './pages/SuccessPage';

const AnimatedRoutes = () => {
  const location = useLocation();

  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        {/* Entry redirection */}
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<RequireAuth><AppLayout><DashboardPage /></AppLayout></RequireAuth>} />

        {/* Core User Routes */}
        <Route path="/foods" element={<RequireAuth><AppLayout><FoodsPage /></AppLayout></RequireAuth>} />
        <Route path="/foods/:id" element={<RequireAuth><AppLayout><FoodDetailPage /></AppLayout></RequireAuth>} />
        <Route path="/recipes" element={<RequireAuth><AppLayout><RecipesPage /></AppLayout></RequireAuth>} />
        <Route path="/recipes/:id" element={<RequireAuth><AppLayout><RecipeDetailPage /></AppLayout></RequireAuth>} />
        <Route path="/goals" element={<RequireAuth><AppLayout><GoalsPage /></AppLayout></RequireAuth>} />
        <Route path="/profile" element={<RequireAuth><AppLayout><ProfilePage /></AppLayout></RequireAuth>} />
        <Route path="/ai" element={<RequireAuth><AppLayout><AiPage /></AppLayout></RequireAuth>} />
        <Route path="/chat" element={<RequireAuth><AppLayout><ChatPage /></AppLayout></RequireAuth>} />
        <Route path="/food-logs" element={<RequireAuth><AppLayout><FoodLogPage /></AppLayout></RequireAuth>} />

        {/* Supporting Existing Routes */}
        <Route path="/plan" element={<RequireAuth><AppLayout><PlanPage /></AppLayout></RequireAuth>} />
        <Route path="/shopping-list" element={<RequireAuth><AppLayout><ShoppingListPage /></AppLayout></RequireAuth>} />
        <Route path="/stats" element={<RequireAuth><AppLayout><StatsPage /></AppLayout></RequireAuth>} />
        <Route path="/settings" element={<RequireAuth><AppLayout><SettingsPage /></AppLayout></RequireAuth>} />
        <Route path="/admin/*" element={<RequireAuth><AdminLayout /></RequireAuth>} />
        
        {/* Auth Routes */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/otp-verification" element={<OTPVerificationPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />
        <Route path="/success" element={<SuccessPage />} />
      </Routes>
    </AnimatePresence>
  );
};

const AppContent = () => {
  const { isLoadingAuth } = useAuth();

  if (isLoadingAuth) {
    return <FullScreenLoader message="Đang khởi tạo phiên đăng nhập..." />;
  }

  return (
    <div className="bg-[#0b1116] min-h-screen font-sans overflow-x-hidden">
      <AnimatedRoutes />
    </div>
  );
};

function App() {
  return (
    <Router>
      <AuthProvider>
        <AppContent />
      </AuthProvider>
    </Router>
  );
}

export default App;
