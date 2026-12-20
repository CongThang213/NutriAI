import { useMemo } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Menu } from 'lucide-react';
import { useAuth } from '../../contexts/useAuth';

const breadcrumbLabels = {
  users: 'Người dùng',
  foods: 'Thực phẩm',
  recipes: 'Công thức',
};

const humanizeSegment = (segment) =>
  segment
    .replace(/[-_]/g, ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase());

const AdminHeader = ({ onSidebarToggle }) => {
  const { user } = useAuth();
  const displayName = user?.name || 'Admin';
  const location = useLocation();
  const breadcrumbs = useMemo(() => {
    const parts = location.pathname.split('/').filter(Boolean);
    const extra = parts[0] === 'admin' ? parts.slice(1) : parts;
    const base = [{ label: 'Dashboard', path: '/admin' }];
    const extras = extra.map((segment, index) => ({
      label: breadcrumbLabels[segment] ?? humanizeSegment(segment),
      path: `/admin/${extra.slice(0, index + 1).join('/')}`,
    }));
    return [...base, ...extras];
  }, [location.pathname]);

  return (
    <header className="sticky top-0 z-10 border-b border-slate-100 bg-white/70 backdrop-blur">
      <div className="flex flex-wrap items-center justify-between gap-4 px-4 py-3 md:px-6">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={onSidebarToggle}
            className="rounded-full border border-slate-200 p-2 text-slate-600 transition hover:border-slate-300 hover:text-slate-900 md:hidden"
            aria-label="Toggle sidebar"
          >
            <Menu className="h-5 w-5" />
          </button>
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Admin Panel</p>
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-600">
              {breadcrumbs.map((crumb, index) => (
                <span key={crumb.path} className="flex items-center gap-2 text-xs text-slate-600">
                  {index > 0 && <span className="text-slate-300">/</span>}
                  <span>{crumb.label}</span>
                </span>
              ))}
            </div>
          </div>
        </div>
        <div className="flex flex-1 items-center gap-3 md:flex-none md:w-auto">
          <Link to="/dashboard" className="rounded-full border border-slate-200 px-4 py-2 text-sm text-slate-600 transition hover:border-slate-300 hover:text-slate-800">
            ← Về ứng dụng
          </Link>
          <div className="flex items-center gap-3 rounded-full border border-slate-200 px-3 py-1">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-emerald-100 text-xs font-semibold uppercase text-emerald-600">
              {displayName.slice(0, 2)}
            </div>
            <div className="text-left">
              <p className="text-sm font-semibold text-slate-700">{displayName}</p>
              <p className="text-xs text-slate-500">Quản trị viên</p>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default AdminHeader;