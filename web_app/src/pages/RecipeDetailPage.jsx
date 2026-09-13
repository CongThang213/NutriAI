import React from 'react';
import { ChefHat, ArrowLeft } from 'lucide-react';
import { Link, useParams } from 'react-router-dom';
import PageTransition from '../components/PageTransition';

const RecipeDetailPage = () => {
  const { id } = useParams();

  return (
    <PageTransition>
      <div className="min-h-[calc(100vh-80px)] px-6 py-12 max-w-5xl mx-auto text-white">
        <div className="mb-8">
          <Link
            to="/recipes"
            className="inline-flex items-center gap-2 text-sm text-gray-400 hover:text-emerald-400 transition-colors mb-4"
          >
            <ArrowLeft size={16} /> Quay lại Danh sách Công thức
          </Link>
          <div className="flex items-center gap-3 mb-2">
            <div className="p-3 bg-emerald-500/10 border border-emerald-500/30 rounded-2xl text-emerald-400">
              <ChefHat size={28} />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-white">Chi tiết Công thức</h1>
              <p className="text-gray-400 text-sm">Mã công thức: <span className="font-mono text-gray-300">{id}</span></p>
            </div>
          </div>
        </div>

        <div className="bg-[#141c24] border border-gray-800 rounded-3xl p-12 text-center">
          <div className="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 mb-4">
            Sắp ra mắt trong Milestone tiếp theo
          </div>
          <h2 className="text-xl font-semibold text-white mb-2">Hướng dẫn và nguyên liệu</h2>
          <p className="text-gray-400 max-w-md mx-auto text-sm leading-relaxed mb-6">
            Bảng nguyên liệu kèm định lượng, hướng dẫn từng bước và thông tin dinh dưỡng tổng thể sẽ được hoàn thiện ở Milestone công thức.
          </p>
          <Link
            to="/recipes"
            className="inline-flex items-center px-5 py-2.5 bg-emerald-500 hover:bg-emerald-600 text-white text-sm font-medium rounded-xl transition-colors"
          >
            Về trang công thức
          </Link>
        </div>
      </div>
    </PageTransition>
  );
};

export default RecipeDetailPage;
