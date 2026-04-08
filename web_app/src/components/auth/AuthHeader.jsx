import React from 'react';
import { Link } from 'react-router-dom';
import { Mail, ArrowLeft, Headphones, LogIn } from 'lucide-react';

const AuthHeader = () => (
  <div className="flex items-center justify-between px-8 py-4 bg-[#0b1116]/80 backdrop-blur-md border-b border-gray-800">
    {/* Logo */}
    <div className="flex items-center gap-2">
      <div className="w-8 h-8 bg-[#10b981] rounded-lg flex items-center justify-center text-white font-bold shadow-[0_0_15px_rgba(16,185,129,0.5)]">
        N
      </div>
      <span className="text-xl font-bold text-white tracking-tight">NutriSmartAI</span>
    </div>

    {/* Right Links */}
    <div className="flex items-center gap-6">
      <Link to="/about" className="text-gray-400 hover:text-white text-sm font-medium transition-colors">
        Về chúng tôi
      </Link>
      <Link to="/support" className="text-gray-400 hover:text-white text-sm font-medium transition-colors flex items-center gap-1">
        <Headphones size={16} />
        Hỗ trợ
      </Link>
      <Link 
        to="/login" 
        className="flex items-center gap-2 px-4 py-2 bg-[#141c24] border border-gray-700 hover:border-[#10b981] rounded-xl text-white text-sm font-medium transition-colors"
      >
        <LogIn size={16} className="text-[#10b981]" />
        Đăng nhập
      </Link>
    </div>
  </div>
);

const AuthFooter = () => (
  <div className="text-center py-6">
    <p className="text-xs text-gray-500">
      © 2024 NutriSmartAI. All rights reserved.
    </p>
  </div>
);

export { AuthHeader, AuthFooter };