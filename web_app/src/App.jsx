import { lazy, Suspense } from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation, Navigate } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import FullScreenLoader from './components/FullScreenLoader';
import RequireAuth from './components/RequireAuth';
import RequireAdmin from './components/RequireAdmin';
const DashboardPage = lazy(() => import('./pages/DashboardPage'));
import AppLayout from './layouts/AppLayout';
const PlanPage = lazy(() => import('./pages/PlanPage'));
const StatsPage = lazy(() => import('./pages/StatsPage'));
const ProfilePage = lazy(() => import('./pages/ProfilePage'));
const SettingsPage = lazy(() => import('./pages/SettingsPage'));
const FoodsPage = lazy(() => import('./pages/FoodsPage'));
const FoodDetailPage = lazy(() => import('./pages/FoodDetailPage'));
const RecipesPage = lazy(() => import('./pages/RecipesPage'));
const RecipeDetailPage = lazy(() => import('./pages/RecipeDetailPage'));
const GoalsPage = lazy(() => import('./pages/GoalsPage'));
const AiPage = lazy(() => import('./pages/AiPage'));
const ChatPage = lazy(() => import('./pages/ChatPage'));
const FoodLogPage = lazy(() => import('./pages/FoodLogPage'));
const ShoppingListPage = lazy(() => import('./pages/ShoppingListPage'));
const AdminLayout = lazy(() => import('./layouts/admin/AdminLayout'));
import { AuthProvider } from './contexts/AuthProvider';
import { useAuth } from './contexts/useAuth';

// Auth Pages
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';

const AnimatedRoutes = () => {
  const location = useLocation();

  return (
    <AnimatePresence mode="wait">
      <Suspense fallback={<FullScreenLoader message="Đang tải trang..." />}>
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
        <Route path="/admin/*" element={<RequireAdmin><AdminLayout /></RequireAdmin>} />
        
        {/* Auth Routes */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
      </Routes>
      </Suspense>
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
