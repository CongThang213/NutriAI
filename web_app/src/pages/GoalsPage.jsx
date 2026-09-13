import React from 'react';
import { Target, ArrowLeft } from 'lucide-react';
import { Link } from 'react-router-dom';
import PageTransition from '../components/PageTransition';

const GoalsPage = () => {
  return (
    <PageTransition>
      <div className="min-h-[calc(100vh-80px)] px-6 py-12 max-w-5xl mx-auto text-white">
        <div className="mb-8">
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-2 text-sm text-gray-400 hover:text-emerald-400 transition-colors mb-4"
          >
            <ArrowLeft size={16} /> Quay lại Tổng quan
          </Link>
          <div className="flex items-center gap-3 mb-2">
            <div className="p-3 bg-emerald-500/10 border border-emerald-500/30 rounded-2xl text-emerald-400">
              <Target size={28} />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-white">Mục tiêu Dinh dưỡng</h1>
              <p className="text-gray-400 text-sm">Thiết lập mục tiêu cân nặng, tính toán calo và phân bổ macro</p>
            </div>
          </div>
        </div>

        <div className="bg-[#141c24] border border-gray-800 rounded-3xl p-12 text-center">
          <div className="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 mb-4">
            Sắp ra mắt trong Milestone tiếp theo
          </div>
          <h2 className="text-xl font-semibold text-white mb-2">Cá nhân hóa mục tiêu dinh dưỡng</h2>
          <p className="text-gray-400 max-w-md mx-auto text-sm leading-relaxed mb-6">
            Giao diện cấu hình mục tiêu (giảm cân, tăng cân, duy trì cân nặng), tự động tính toán BMR/TDEE và phân bổ protein, carbs, chất béo sẽ được triển khai trong Milestone tiếp theo.
          </p>
          <Link
            to="/dashboard"
            className="inline-flex items-center px-5 py-2.5 bg-emerald-500 hover:bg-emerald-600 text-white text-sm font-medium rounded-xl transition-colors"
          >
            Về trang Tổng quan
          </Link>
        </div>
      </div>
    </PageTransition>
  );
};

export default GoalsPage;
