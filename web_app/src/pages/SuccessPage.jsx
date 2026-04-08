import React from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Check, Home, ArrowRight } from 'lucide-react';
import AuthCardLayout from '../layouts/AuthCardLayout';

const SuccessPage = () => {
  const navigate = useNavigate();

  return (
    <AuthCardLayout>
      <div className="text-center space-y-6">
        {/* Success Icon */}
        <div className="flex justify-center">
          <div className="w-20 h-20 bg-[#10b981] rounded-full flex items-center justify-center shadow-[0_0_30px_rgba(16,185,129,0.4)]">
            <Check className="w-10 h-10 text-white" />
          </div>
        </div>

        {/* Success Message */}
        <div>
          <h2 className="text-2xl font-bold text-white mb-3">Thiết lập thành công!</h2>
          <p className="text-gray-400 text-sm leading-relaxed">
            Tài khoản của bạn đã sẵn sàng cho hành trình<br />
            <span className="text-[#10b981] font-medium">dinh dưỡng mới</span> cùng NutriSmartAI.
          </p>
        </div>

        {/* Info Card */}
        <div className="bg-[#0b1116] rounded-xl p-4 border border-gray-800 text-left">
          <p className="text-gray-400 text-xs mb-3">
            Tài khoản của bạn đã được xác minh và kích hoạt đầy đủ. Bạn có thể:
          </p>
          <ul className="space-y-2">
            <li className="flex items-center gap-2 text-sm text-gray-300">
              <Check className="w-4 h-4 text-[#10b981]" />
              Truy cập tất cả tính năng Premium
            </li>
            <li className="flex items-center gap-2 text-sm text-gray-300">
              <Check className="w-4 h-4 text-[#10b981]" />
              Đồng bộ dữ liệu trên mọi thiết bị
            </li>
            <li className="flex items-center gap-2 text-sm text-gray-300">
              <Check className="w-4 h-4 text-[#10b981]" />
              Nhận hỗ trợ từ chuyên gia AI 24/7
            </li>
          </ul>
        </div>

        {/* Buttons */}
        <div className="space-y-3 pt-2">
          <button
            onClick={() => navigate('/login')}
            className="w-full bg-[#10b981] hover:bg-[#059669] text-white font-semibold py-3.5 px-4 rounded-xl transition-all duration-200 hover:shadow-[0_0_20px_rgba(16,185,129,0.4)] flex items-center justify-center gap-2"
          >
            Đăng nhập ngay
            <ArrowRight className="w-4 h-4" />
          </button>

          <Link
            to="/"
            className="w-full flex items-center justify-center gap-2 px-4 py-3.5 bg-[#0b1116] border border-gray-700 hover:border-gray-600 rounded-xl text-gray-300 font-medium transition-all"
          >
            <Home className="w-4 h-4" />
            Về trang chủ
          </Link>
        </div>
      </div>
    </AuthCardLayout>
  );
};

export default SuccessPage;