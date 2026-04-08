import { useState } from 'react';
import { Outlet, useRoutes } from 'react-router-dom';
import AdminHeader from '../../components/admin/AdminHeader';
import AdminSidebar from '../../components/admin/AdminSidebar';
import Dashboard from '../../pages/admin/Dashboard';
import UsersPage from '../../pages/admin/UsersPage';
import FoodsPage from '../../pages/admin/FoodsPage';
import RecipesPage from '../../pages/admin/RecipesPage';
import AIModelsPage from '../../pages/admin/AIModelsPage';
import KnowledgePage from '../../pages/admin/KnowledgePage';
import SettingsPage from '../../pages/admin/SettingsPage';

const adminRoutesConfig = [
  { path: '', element: <Dashboard /> },
  { path: 'users', element: <UsersPage /> },
  { path: 'foods', element: <FoodsPage /> },
  { path: 'recipes', element: <RecipesPage /> },
  { path: 'ai-models', element: <AIModelsPage /> },
  { path: 'knowledge', element: <KnowledgePage /> },
  { path: 'settings', element: <SettingsPage /> },
];

const AdminLayout = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const routes = useRoutes(adminRoutesConfig);

  return (
    <div className="min-h-screen bg-slate-50">
      <AdminSidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <div className="min-h-screen md:pl-64">
        <AdminHeader onSidebarToggle={() => setSidebarOpen((open) => !open)} />
        <main className="px-4 py-6 md:px-10">
          {routes}
        </main>
      </div>
    </div>
  );
};

export default AdminLayout;