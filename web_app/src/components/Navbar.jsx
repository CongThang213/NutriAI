import React, { useState } from 'react';
import { LayoutDashboard, BookOpen, Apple, ChefHat, Target, User, Sparkles, LogOut, LogIn, UserPlus, Menu, X, CalendarDays, ShoppingCart, BarChart3, Bot, ShieldCheck } from 'lucide-react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/useAuth';

const Navbar = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { isAuthenticated, user, logout } = useAuth();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navItems = [
    { path: '/dashboard', label: 'Tổng quan', icon: LayoutDashboard },
    { path: '/food-logs', label: 'Nhật ký', icon: BookOpen },
    { path: '/plan', label: 'Kế hoạch', icon: CalendarDays },
    { path: '/shopping-list', label: 'Đi chợ', icon: ShoppingCart },
    { path: '/stats', label: 'Thống kê', icon: BarChart3 },
    { path: '/chat', label: 'Trợ lý AI', icon: Bot },
    { path: '/ai', label: 'AI Nhận diện', icon: Sparkles },
    { path: '/foods', label: 'Thực phẩm', icon: Apple },
    { path: '/recipes', label: 'Công thức', icon: ChefHat },
    { path: '/goals', label: 'Mục tiêu', icon: Target },
    { path: '/profile', label: 'Hồ sơ', icon: User },
    ...(user?.isAdmin ? [{ path: '/admin', label: 'Quản trị', icon: ShieldCheck }] : []),
  ];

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
    <header className="sticky top-0 z-50 w-full bg-[#0b1116]/90 backdrop-blur-md border-b border-gray-800/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Brand Logo */}
          <Link to="/dashboard" className="flex items-center gap-2.5 group">
            <div className="w-9 h-9 bg-emerald-500 rounded-xl flex items-center justify-center text-white font-bold text-lg shadow-md shadow-emerald-500/20 group-hover:scale-105 transition-transform">
              N
            </div>
            <div className="flex flex-col">
              <span className="text-lg font-bold text-white tracking-tight">NutriAI</span>
              <span className="text-[10px] text-emerald-400 font-medium tracking-wide -mt-1 hidden sm:inline">SMART NUTRITION</span>
            </div>
          </Link>

          {/* Desktop Navigation Links */}
          <nav className="hidden md:flex items-center gap-1.5 bg-[#141c24]/80 p-1 rounded-2xl border border-gray-800">
            {navItems.map((item) => {
              const active = isItemActive(item.path);
              const Icon = item.icon;

              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`px-3.5 py-1.5 rounded-xl flex items-center gap-2 text-sm font-medium transition-all ${
                    active
                      ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 shadow-sm'
                      : 'text-gray-400 hover:text-gray-200 hover:bg-gray-800/50'
                  }`}
                >
                  <Icon size={16} className={active ? 'text-emerald-400' : 'text-gray-400'} />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>

          {/* User Profile & Actions (Desktop) */}
          <div className="hidden md:flex items-center gap-3">
            {isAuthenticated ? (
              <div className="flex items-center gap-3">
                {/* User Info Badge */}
                <Link
                  to="/profile"
                  className="flex items-center gap-2.5 px-2.5 py-1.5 rounded-xl hover:bg-gray-800/60 transition-colors border border-transparent hover:border-gray-700/60"
                  title="Xem hồ sơ cá nhân"
                >
                  <div className="w-8 h-8 rounded-full bg-emerald-500/20 border border-emerald-500/40 text-emerald-400 flex items-center justify-center font-bold text-xs">
                    {initial}
                  </div>
                  <div className="text-left text-xs max-w-[130px] truncate">
                    <p className="font-semibold text-gray-200 truncate">{displayName}</p>
                    {user?.email && user?.email !== displayName && (
                      <p className="text-[11px] text-gray-500 truncate">{user.email}</p>
                    )}
                  </div>
                </Link>

                {/* Logout Button */}
                <button
                  onClick={handleLogout}
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-[#141c24] border border-gray-700 hover:border-red-500/50 rounded-xl text-gray-300 hover:text-red-400 text-xs font-medium transition-colors"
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
                  className="flex items-center gap-1.5 px-3 py-1.5 text-gray-300 hover:text-white text-xs font-medium transition-colors"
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
              <div className="w-7 h-7 rounded-full bg-emerald-500/20 border border-emerald-500/40 text-emerald-400 flex items-center justify-center font-bold text-xs">
                {initial}
              </div>
            )}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 rounded-xl text-gray-400 hover:text-white hover:bg-gray-800/60 transition-colors"
              aria-label="Toggle menu"
            >
              {mobileMenuOpen ? <X size={22} /> : <Menu size={22} />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu Dropdown */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-gray-800/80 bg-[#0e161d] px-4 pt-3 pb-5 space-y-3">
          {isAuthenticated && (
            <div className="flex items-center justify-between pb-3 border-b border-gray-800">
              <div className="flex items-center gap-2.5">
                <div className="w-9 h-9 rounded-full bg-emerald-500/20 border border-emerald-500/40 text-emerald-400 flex items-center justify-center font-bold text-sm">
                  {initial}
                </div>
                <div className="text-left text-xs">
                  <p className="font-semibold text-gray-200">{displayName}</p>
                  {user?.email && (
                    <p className="text-[11px] text-gray-400">{user.email}</p>
                  )}
                </div>
              </div>
              <button
                onClick={handleLogout}
                className="flex items-center gap-1 px-3 py-1.5 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-xs font-medium"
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
                      ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/20 font-semibold'
                      : 'text-gray-300 hover:text-white hover:bg-gray-800/50'
                  }`}
                >
                  <Icon size={18} className={active ? 'text-emerald-400' : 'text-gray-400'} />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </div>

          {!isAuthenticated && (
            <div className="pt-2 border-t border-gray-800 grid grid-cols-2 gap-2">
              <Link
                to="/login"
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center justify-center gap-1.5 py-2 px-3 border border-gray-700 rounded-xl text-xs font-medium text-gray-300 hover:text-white"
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
