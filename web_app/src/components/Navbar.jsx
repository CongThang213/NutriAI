import React from 'react';
import { LayoutDashboard, Apple, ChefHat, Target, User, Sun, LogOut, LogIn, UserPlus } from 'lucide-react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { motion as Motion } from 'framer-motion';
import { useAuth } from '../contexts/useAuth';

const Navbar = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { isAuthenticated, user, logout } = useAuth();

  const navItems = [
    { path: '/dashboard', label: 'Tổng quan', icon: LayoutDashboard },
    { path: '/foods', label: 'Thực phẩm', icon: Apple },
    { path: '/recipes', label: 'Công thức', icon: ChefHat },
    { path: '/goals', label: 'Mục tiêu', icon: Target },
    { path: '/profile', label: 'Hồ sơ', icon: User },
  ];

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav className="flex items-center justify-between px-8 py-4 bg-[#0b1116]/80 backdrop-blur-md border-b border-gray-800 sticky top-0 z-50">
      {/* Logo */}
      <Link to="/dashboard" className="flex items-center gap-2">
        <div className="w-8 h-8 bg-[#10b981] rounded-lg flex items-center justify-center text-white font-bold shadow-[0_0_15px_rgba(16,185,129,0.5)]">N</div>
        <span className="text-xl font-bold text-white tracking-tight">NutriSmartAI</span>
      </Link>

      {/* Menu Links */}
      <div className="flex gap-2 bg-[#141c24]/50 p-1.5 rounded-2xl border border-gray-800/50">
        {navItems.map((item) => {
          const isActive = location.pathname === item.path || (item.path === '/dashboard' && location.pathname === '/');
          const Icon = item.icon;

          return (
            <Link 
              key={item.path} 
              to={item.path} 
              className={`relative px-4 py-2 rounded-xl flex items-center gap-2 text-sm font-medium transition-colors z-10 ${isActive ? 'text-white' : 'text-gray-400 hover:text-gray-200'}`}
            >
              {isActive && (
                <Motion.div
                  layoutId="navbar-indicator"
                  className="absolute inset-0 bg-[#1a2530] rounded-xl"
                  transition={{ type: "spring", bounce: 0.2, duration: 0.6 }}
                  style={{ zIndex: -1 }}
                />
              )}
              <Icon size={18} className={isActive ? "text-[#10b981]" : ""} />
              {item.label}
            </Link>
          );
        })}
      </div>

      {/* User Actions */}
      <div className="flex items-center gap-4">
        <button className="p-2 hover:bg-[#141c24] rounded-full transition-colors text-gray-400 hover:text-yellow-400">
          <Sun size={20} />
        </button>
        
        {isAuthenticated ? (
          <div className="flex items-center gap-3">
            {/* Avatar */}
            <div className="w-9 h-9 rounded-full bg-[#10b981] overflow-hidden border-2 border-[#141c24] ring-2 ring-[#10b981]/20 cursor-pointer">
              <img 
                src={user?.avatar || "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?auto=format&fit=crop&q=80&w=100"} 
                alt="User" 
              />
            </div>
            {/* Logout Button */}
            <button 
              onClick={handleLogout}
              className="flex items-center gap-2 px-4 py-2 bg-[#141c24] border border-gray-700 hover:border-red-500/50 rounded-xl text-gray-300 hover:text-red-400 text-sm font-medium transition-colors"
            >
              <LogOut size={16} />
              Đăng xuất
            </button>
          </div>
        ) : (
          <div className="flex items-center gap-3">
            <Link 
              to="/login"
              className="flex items-center gap-2 px-4 py-2 text-gray-300 hover:text-white text-sm font-medium transition-colors"
            >
              <LogIn size={16} />
              Đăng nhập
            </Link>
            <Link 
              to="/register"
              className="flex items-center gap-2 px-4 py-2 bg-[#10b981] hover:bg-[#059669] text-white text-sm font-semibold rounded-xl transition-colors"
            >
              <UserPlus size={16} />
              Đăng ký
            </Link>
          </div>
        )}
      </div>
    </nav>
  );
};

export default Navbar;