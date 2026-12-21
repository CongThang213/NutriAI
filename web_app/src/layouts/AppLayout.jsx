import React from 'react';
import { Outlet } from 'react-router-dom';
import Navbar from '../components/Navbar';

const AppLayout = ({ children }) => {
  return (
    <div className="min-h-screen bg-cream text-slate-800 flex flex-col font-sans selection:bg-[#10b981]/30 selection:text-slate-800">
      {/* Sticky responsive navigation header */}
      <Navbar />

      {/* Main content area */}
      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children || <Outlet />}
      </main>

      {/* Simple, unobtrusive application footer */}
      <footer className="border-t border-slate-200/80 bg-cream py-6 px-4">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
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
