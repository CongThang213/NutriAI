import { useState } from 'react';
import { Outlet, useRoutes } from 'react-router-dom';
import AdminHeader from '../../components/admin/AdminHeader';
import AdminSidebar from '../../components/admin/AdminSidebar';
import Dashboard from '../../pages/admin/Dashboard';
import UsersPage from '../../pages/admin/UsersPage';
import FoodsPage from '../../pages/admin/FoodsPage';
import RecipesPage from '../../pages/admin/RecipesPage';

const adminRoutesConfig = [
  { path: '', element: <Dashboard /> },
  { path: 'users', element: <UsersPage /> },
  { path: 'foods', element: <FoodsPage /> },
  { path: 'recipes', element: <RecipesPage /> },
];

const AdminLayout = () => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const routes = useRoutes(adminRoutesConfig);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800">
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