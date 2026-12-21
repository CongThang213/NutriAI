import React from 'react';
import { Outlet } from 'react-router-dom';
import Navbar from '../components/Navbar';

const AppLayout = ({ children }) => {
  return (
    <div className="min-h-screen bg-[#0b1116] text-white flex flex-col font-sans selection:bg-[#10b981]/30 selection:text-white">
      {/* Sticky responsive navigation header */}
      <Navbar />

      {/* Main content area */}
      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children || <Outlet />}
      </main>

      {/* Simple, unobtrusive application footer */}
      <footer className="border-t border-gray-800/80 bg-[#0b1116] py-6 px-4">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-gray-500">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            <span>NutriSmartAI v1.0 — Nền tảng Dinh dưỡng Cá nhân hóa</span>
          </div>
          <p>© 2026 NutriAI. Bảo lưu mọi quyền.</p>
        </div>
      </footer>
    </div>
  );
};

export default AppLayout;
