import { BrowserRouter as Router, Routes, Route, useLocation, Navigate } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import Navbar from './components/Navbar';
import FullScreenLoader from './components/FullScreenLoader';
import RequireAuth from './components/RequireAuth';
import HomePage from './pages/HomePage';
import PlanPage from './pages/PlanPage';
import StatsPage from './pages/StatsPage';
import ProfilePage from './pages/ProfilePage';
import SettingsPage from './pages/SettingsPage';
import FoodsPage from './pages/FoodsPage';
import FoodDetailPage from './pages/FoodDetailPage';
import RecipesPage from './pages/RecipesPage';
import RecipeDetailPage from './pages/RecipeDetailPage';
import GoalsPage from './pages/GoalsPage';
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

// Auth pages that don't show Navbar
const authPaths = ['/login', '/register', '/forgot-password', '/otp-verification', '/reset-password', '/success'];

const AnimatedRoutes = () => {
  const location = useLocation();

  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        {/* Entry redirection */}
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<RequireAuth><HomePage /></RequireAuth>} />

        {/* Core User Routes */}
        <Route path="/foods" element={<RequireAuth><FoodsPage /></RequireAuth>} />
        <Route path="/foods/:id" element={<RequireAuth><FoodDetailPage /></RequireAuth>} />
        <Route path="/recipes" element={<RequireAuth><RecipesPage /></RequireAuth>} />
        <Route path="/recipes/:id" element={<RequireAuth><RecipeDetailPage /></RequireAuth>} />
        <Route path="/goals" element={<RequireAuth><GoalsPage /></RequireAuth>} />
        <Route path="/profile" element={<RequireAuth><ProfilePage /></RequireAuth>} />

        {/* Supporting Existing Routes */}
        <Route path="/plan" element={<RequireAuth><PlanPage /></RequireAuth>} />
        <Route path="/stats" element={<RequireAuth><StatsPage /></RequireAuth>} />
        <Route path="/settings" element={<RequireAuth><SettingsPage /></RequireAuth>} />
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
  const location = useLocation();
  const showNavbar = !authPaths.includes(location.pathname);
  const { isLoadingAuth } = useAuth();

  if (isLoadingAuth) {
    return <FullScreenLoader message="Dang khoi tao phien dang nhap..." />;
  }

  return (
    <div className="bg-[#0b1116] min-h-screen font-sans overflow-x-hidden">
      {showNavbar && <Navbar />}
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