import React, { useEffect, useRef, useState } from 'react';
import { LayoutDashboard, BookOpen, Apple, ChefHat, Target, User, Sparkles, LogOut, LogIn, UserPlus, Menu, X, CalendarDays, ShoppingCart, BarChart3, Bot, ShieldCheck, ChevronDown, LayoutGrid } from 'lucide-react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/useAuth';

const Navbar = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { isAuthenticated, user, logout } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const [moreOpen, setMoreOpen] = useState(false);
  const moreRef = useRef(null);

  useEffect(() => {
    const close = (e) => {
      if (moreRef.current && !moreRef.current.contains(e.target)) setMoreOpen(false);
    };
    document.addEventListener('mousedown', close);
    return () => document.removeEventListener('mousedown', close);
  }, []);

  // 4 mục chính luôn hiện; phần còn lại gom vào menu "Khám phá" cho gọn
  const primaryItems = [
    { path: '/dashboard', label: 'Tổng quan', icon: LayoutDashboard },
    { path: '/food-logs', label: 'Nhật ký', icon: BookOpen },
    { path: '/plan', label: 'Kế hoạch', icon: CalendarDays },
    { path: '/chat', label: 'Trợ lý AI', icon: Bot },
  ];

  const moreItems = [
    { path: '/shopping-list', label: 'Đi chợ', icon: ShoppingCart },
    { path: '/stats', label: 'Thống kê', icon: BarChart3 },
    { path: '/ai', label: 'AI Nhận diện', icon: Sparkles },
    { path: '/foods', label: 'Thực phẩm', icon: Apple },
    { path: '/recipes', label: 'Công thức', icon: ChefHat },
    { path: '/goals', label: 'Mục tiêu', icon: Target },
    { path: '/profile', label: 'Hồ sơ', icon: User },
    ...(user?.isAdmin ? [{ path: '/admin', label: 'Quản trị', icon: ShieldCheck }] : []),
  ];

  const navItems = [...primaryItems, ...moreItems];

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const displayName = user?.full_name || user?.name || user?.email || 'Người dùng';
  const initial = (user?.full_name || user?.name || user?.email || 'U').charAt(0).toUpperCase();

  const isItemActive = (path) => {
    if (path === '/dashboard') {
      return location.pathname === '/dashboard' || location.pathname === '/';
    }
    return location.pathname === path || location.pathname.startsWith(`${path}/`);
  };

  return (
    <header className="sticky top-0 z-50 w-full bg-cream/90 backdrop-blur-md border-b border-slate-200/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Brand Logo */}
          <Link to="/dashboard" className="flex items-center gap-2.5 group">
            <div className="w-9 h-9 bg-emerald-500 rounded-xl flex items-center justify-center text-white font-bold text-lg shadow-md shadow-emerald-500/20 group-hover:scale-105 transition-transform">
              N
            </div>
            <div className="flex flex-col">
              <span className="text-lg font-bold text-slate-800 tracking-tight">NutriAI</span>
              <span className="text-[10px] text-emerald-600 font-medium tracking-wide -mt-1 hidden sm:inline">SMART NUTRITION</span>
            </div>
          </Link>

          {/* Desktop Navigation Links */}
          <nav className="hidden md:flex items-center gap-1.5 bg-white p-1 rounded-2xl border border-slate-200 shadow-sm">
            {primaryItems.map((item) => {
              const active = isItemActive(item.path);
              const Icon = item.icon;

              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`px-3.5 py-1.5 rounded-xl flex items-center gap-2 text-sm font-medium transition-all ${
                    active
                      ? 'bg-emerald-500 text-white shadow-sm'
                      : 'text-slate-500 hover:text-slate-800 hover:bg-slate-100'
                  }`}
                >
                  <Icon size={16} />
                  <span>{item.label}</span>
                </Link>
              );
            })}

            <div className="relative" ref={moreRef}>
              <button
                type="button"
                onClick={() => setMoreOpen((v) => !v)}
                aria-expanded={moreOpen}
                className={`px-3.5 py-1.5 rounded-xl flex items-center gap-2 text-sm font-medium transition-all ${
                  moreItems.some((i) => isItemActive(i.path))
                    ? 'bg-emerald-500 text-white shadow-sm'
                    : 'text-slate-500 hover:text-slate-800 hover:bg-slate-100'
                }`}
              >
                <LayoutGrid size={16} />
                <span>Khám phá</span>
                <ChevronDown size={14} className={`transition-transform ${moreOpen ? 'rotate-180' : ''}`} />
              </button>
              {moreOpen && (
                <div className="absolute right-0 mt-2 w-56 rounded-2xl border border-slate-200 bg-white p-1.5 shadow-lg">
                  {moreItems.map((item) => {
                    const Icon = item.icon;
                    const active = isItemActive(item.path);
                    return (
                      <Link
                        key={item.path}
                        to={item.path}
                        onClick={() => setMoreOpen(false)}
                        className={`flex items-center gap-3 rounded-xl px-3 py-2 text-sm transition-colors ${
                          active ? 'bg-emerald-50 font-semibold text-emerald-700' : 'text-slate-600 hover:bg-slate-50'
                        }`}
                      >
                        <Icon size={16} className={active ? 'text-emerald-600' : 'text-slate-400'} />
                        {item.label}
                      </Link>
                    );
                  })}
                </div>
              )}
            </div>
          </nav>

          {/* User Profile & Actions (Desktop) */}
          <div className="hidden md:flex items-center gap-3">
            {isAuthenticated ? (
              <div className="flex items-center gap-3">
                {/* User Info Badge */}
                <Link
                  to="/profile"
                  className="flex items-center gap-2.5 px-2.5 py-1.5 rounded-xl hover:bg-slate-100/60 transition-colors border border-transparent hover:border-slate-200/60"
                  title="Xem hồ sơ cá nhân"
                >
                  <div className="w-8 h-8 rounded-full bg-emerald-500/20 border border-emerald-500/40 text-emerald-600 flex items-center justify-center font-bold text-xs">
                    {initial}
                  </div>
                  <div className="text-left text-xs max-w-[130px] truncate">
                    <p className="font-semibold text-slate-700 truncate">{displayName}</p>
                    {user?.email && user?.email !== displayName && (
                      <p className="text-[11px] text-slate-500 truncate">{user.email}</p>
                    )}
                  </div>
                </Link>

                {/* Logout Button */}
                <button
                  onClick={handleLogout}
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-white border border-slate-200 hover:border-red-500/50 rounded-xl text-slate-600 hover:text-red-600 text-xs font-medium transition-colors"
                  title="Đăng xuất"
                >
                  <LogOut size={15} />
                  <span>Đăng xuất</span>
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-2">
                <Link
                  to="/login"
                  className="flex items-center gap-1.5 px-3 py-1.5 text-slate-600 hover:text-slate-900 text-xs font-medium transition-colors"
                >
                  <LogIn size={15} />
                  <span>Đăng nhập</span>
                </Link>
                <Link
                  to="/register"
                  className="flex items-center gap-1.5 px-3.5 py-1.5 bg-emerald-500 hover:bg-emerald-600 text-white text-xs font-semibold rounded-xl transition-colors"
                >
                  <UserPlus size={15} />
                  <span>Đăng ký</span>
                </Link>
              </div>
            )}
          </div>

          {/* Mobile Hamburger Button */}
          <div className="flex items-center gap-2 md:hidden">
            {isAuthenticated && (
              <div className="w-7 h-7 rounded-full bg-emerald-500/20 border border-emerald-500/40 text-emerald-600 flex items-center justify-center font-bold text-xs">
                {initial}
              </div>
            )}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 rounded-xl text-slate-500 hover:text-slate-900 hover:bg-slate-100/60 transition-colors"
              aria-label="Toggle menu"
            >
              {mobileMenuOpen ? <X size={22} /> : <Menu size={22} />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu Dropdown */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-slate-200/80 bg-slate-50 px-4 pt-3 pb-5 space-y-3">
          {isAuthenticated && (
            <div className="flex items-center justify-between pb-3 border-b border-slate-200">
              <div className="flex items-center gap-2.5">
                <div className="w-9 h-9 rounded-full bg-emerald-500/20 border border-emerald-500/40 text-emerald-600 flex items-center justify-center font-bold text-sm">
                  {initial}
                </div>
                <div className="text-left text-xs">
                  <p className="font-semibold text-slate-700">{displayName}</p>
                  {user?.email && (
                    <p className="text-[11px] text-slate-500">{user.email}</p>
                  )}
                </div>
              </div>
              <button
                onClick={handleLogout}
                className="flex items-center gap-1 px-3 py-1.5 bg-red-500/10 border border-red-500/30 rounded-lg text-red-600 text-xs font-medium"
              >
                <LogOut size={14} />
                <span>Đăng xuất</span>
              </button>
            </div>
          )}

          {/* Navigation links */}
          <div className="space-y-1">
            {navItems.map((item) => {
              const active = isItemActive(item.path);
              const Icon = item.icon;

              return (
                <Link
                  key={item.path}
                  to={item.path}
                  onClick={() => setMobileMenuOpen(false)}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                    active
                      ? 'bg-emerald-500/15 text-emerald-600 border border-emerald-500/20 font-semibold'
                      : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100/50'
                  }`}
                >
                  <Icon size={18} className={active ? 'text-emerald-600' : 'text-slate-500'} />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </div>

          {!isAuthenticated && (
            <div className="pt-2 border-t border-slate-200 grid grid-cols-2 gap-2">
              <Link
                to="/login"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center justify-center gap-1.5 py-2 px-3 border border-slate-200 rounded-xl text-xs font-medium text-slate-600 hover:text-slate-900"
              >
                <LogIn size={15} />
                <span>Đăng nhập</span>
              </Link>
              <Link
                to="/register"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center justify-center gap-1.5 py-2 px-3 bg-emerald-500 hover:bg-emerald-600 rounded-xl text-xs font-semibold text-white"
              >
                <UserPlus size={15} />
                <span>Đăng ký</span>
              </Link>
            </div>
          )}
        </div>
      )}
    </header>
  );
};

export default Navbar;
