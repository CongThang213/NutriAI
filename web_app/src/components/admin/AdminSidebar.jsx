import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Users,
  ClipboardList,
  BookOpen,
  Cpu,
  FileText,
  Settings,
} from 'lucide-react';

const navItems = [
  { label: 'Dashboard', path: '/admin', icon: LayoutDashboard },
  { label: 'Users', path: '/admin/users', icon: Users },
  { label: 'Food Catalog', path: '/admin/foods', icon: ClipboardList },
  { label: 'Recipes', path: '/admin/recipes', icon: BookOpen },
  { label: 'AI Models', path: '/admin/ai-models', icon: Cpu },
  { label: 'Knowledge', path: '/admin/knowledge', icon: FileText },
  { label: 'Settings', path: '/admin/settings', icon: Settings },
];

const AdminSidebar = ({ isOpen, onClose }) => {
  return (
    <>
      <button
        type="button"
        aria-label="Close sidebar"
        className={`fixed inset-0 z-20 bg-slate-900/50 transition-opacity md:hidden ${
          isOpen ? 'opacity-100 pointer-events-auto' : 'opacity-0 pointer-events-none'
        }`}
        onClick={onClose}
      />
      <aside
        className={`fixed inset-y-0 left-0 z-30 w-64 overflow-y-auto bg-white shadow-2xl transition-transform duration-200 md:static md:translate-x-0 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-center gap-2 px-6 py-5 border-b border-slate-100">
          <span className="text-lg font-semibold text-emerald-600">NutriAI</span>
          <span className="text-xs font-medium uppercase tracking-[0.2em] text-slate-500">Admin</span>
        </div>
        <nav className="px-4 py-6 space-y-1">
          {navItems.map((item) => {
            const IconComponent = item.icon;
            return (
              <NavLink
                key={item.label}
                to={item.path}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium transition ${
                    isActive
                      ? 'bg-emerald-50 text-emerald-600 shadow-sm'
                      : 'text-slate-700 hover:bg-slate-100'
                  }`
                }
                onClick={onClose}
              >
                <IconComponent className="h-5 w-5 flex-shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>
      </aside>
    </>
  );
};

export default AdminSidebar;