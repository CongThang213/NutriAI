import FoodThumb from '../components/FoodThumb';
import React, { useState, useEffect } from 'react';
import {
  Search,
  Apple,
  Flame,
  ChevronLeft,
  ChevronRight,
  Filter,
  AlertCircle,
  RefreshCw,
  CheckCircle,
  X,
  Sparkles,
  ArrowRight,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import PageTransition from '../components/PageTransition';
import { listFoodsApi, searchFoodsApi, listFoodCategoriesApi } from '../api/foodApi';
import { getApiErrorMessage } from '../api/httpClient';

const categoryDisplayNames = {
  fruit: 'Trái cây',
  vegetable: 'Rau củ',
  protein: 'Chất đạm',
  'plant-protein': 'Đạm thực vật',
  'fat-protein': 'Đạm & Béo',
  'protein-fat': 'Đạm & Béo',
  carbs: 'Tinh bột',
  'smart-carbs': 'Carbs phức',
  fat: 'Chất béo',
  'fat-mcts': 'Chất béo lành mạnh',
  fiber: 'Chất xơ',
  soup_base: 'Nước dùng & Canh',
  condiment: 'Gia vị',
  herb: 'Rau thơm & Thảo mộc',
  'medicinal-herb': 'Dược liệu tự nhiên',
  hydration: 'Thức uống & Giải khát',
  probiotics: 'Men vi sinh',
  vitamin: 'Vitamin',
  minerals: 'Khoáng chất',
  electrolytes: 'Điện giải',
  antioxidant: 'Chống oxy hóa',
  wellness: 'Bồi bổ',
  mixed: 'Món ăn hỗn hợp',
  pantry: 'Nguyên liệu khô',
};

const FoodsPage = () => {
  // Search & Filter state
  const [searchInputValue, setSearchInputValue] = useState('');
  const [activeSearch, setActiveSearch] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [categories, setCategories] = useState([]);

  // Pagination & Data state
  const [foods, setFoods] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const limit = 20;

  // Status state
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [retryTrigger, setRetryTrigger] = useState(0);

  // Load categories on mount
  useEffect(() => {
    let isMounted = true;
    const fetchCategories = async () => {
      try {
        const cats = await listFoodCategoriesApi();
        if (isMounted && Array.isArray(cats)) {
          setCategories(cats);
        }
      } catch {
        // Categories are non-critical, list still functions
      }
    };
    fetchCategories();
    return () => {
      isMounted = false;
    };
  }, []);

  // Fetch foods whenever page, activeSearch, or selectedCategory changes
  useEffect(() => {
    let isMounted = true;

    const fetchFoodsData = async () => {
      setIsLoading(true);
      setError(null);

      try {
        const skip = (page - 1) * limit;
        let result;

        // If search term is present, use searchFoodsApi. Otherwise use listFoodsApi.
        if (activeSearch.trim()) {
          result = await searchFoodsApi(activeSearch.trim(), { skip, limit });
        } else {
          result = await listFoodsApi({
            skip,
            limit,
            ...(selectedCategory ? { category: selectedCategory } : {}),
            verifiedOnly: true,
          });
        }

        if (!isMounted) return;

        // Backend response format: { total, foods, page, page_size }
        setFoods(result?.foods || []);
        setTotal(result?.total || 0);
      } catch (err) {
        if (!isMounted) return;
        setError(getApiErrorMessage(err, 'Không thể tải danh sách thực phẩm. Vui lòng thử lại.'));
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    fetchFoodsData();

    return () => {
      isMounted = false;
    };
  }, [page, activeSearch, selectedCategory, retryTrigger]);

  // Search submission
  const handleSearchSubmit = (e) => {
    e.preventDefault();
    const query = searchInputValue.trim();
    setActiveSearch(query);
    setPage(1);
  };

  // Clear search input
  const handleClearSearch = () => {
    setSearchInputValue('');
    setActiveSearch('');
    setPage(1);
  };

  // Category change
  const handleCategorySelect = (cat) => {
    setSelectedCategory(cat);
    setActiveSearch('');
    setSearchInputValue('');
    setPage(1);
  };

  // Reset all filters
  const handleResetFilters = () => {
    setSearchInputValue('');
    setActiveSearch('');
    setSelectedCategory('');
    setPage(1);
  };

  const totalPages = Math.max(1, Math.ceil(total / limit));
  const startIndex = total > 0 ? (page - 1) * limit + 1 : 0;
  const endIndex = Math.min(page * limit, total);

  return (
    <PageTransition>
      <div className="space-y-8 animate-fadeIn">
        {/* Page Header */}
        <div className="p-6 sm:p-8 bg-white/90 border border-slate-200/90 rounded-3xl backdrop-blur-sm shadow-xl">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
            <div className="space-y-2">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-600 border border-emerald-500/20">
                <Apple size={14} />
                <span>Cơ sở dữ liệu dinh dưỡng</span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                Tra cứu Thực phẩm
              </h1>
              <p className="text-sm text-slate-500 max-w-2xl leading-relaxed">
                Khám phá định lượng calo và thành phần đa lượng (protein, tinh bột, chất béo) chuẩn xác trên 100g cho hàng trăm món ăn và nguyên liệu thực phẩm.
              </p>
            </div>

            {/* Total items badge */}
            <div className="flex items-center gap-3 p-3.5 bg-slate-50/60 rounded-2xl border border-slate-200/80 self-start md:self-center">
              <div className="w-10 h-10 rounded-xl bg-emerald-500/10 text-emerald-600 flex items-center justify-center font-bold">
                <Sparkles size={20} />
              </div>
              <div>
                <span className="text-xs text-slate-500 block">Tổng món ăn trong CSDL</span>
                <span className="text-lg font-bold text-slate-800">
                  {total.toLocaleString('vi-VN')} <span className="text-xs font-normal text-slate-500">món</span>
                </span>
              </div>
            </div>
          </div>

          {/* Search & Category Filter Section */}
          <div className="mt-6 pt-6 border-t border-slate-200/80 space-y-4">
            {/* Search Input Form */}
            <form onSubmit={handleSearchSubmit} className="flex gap-2">
              <div className="relative flex-1">
                <Search
                  size={18}
                  className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500 pointer-events-none"
                />
                <input
                  type="text"
                  value={searchInputValue}
                  onChange={(e) => setSearchInputValue(e.target.value)}
                  placeholder="Nhập tên món ăn hoặc nguyên liệu (vd: phở, thịt bò, táo, ức gà)..."
                  className="w-full pl-10 pr-10 py-3 bg-slate-50 border border-slate-200/80 rounded-2xl text-sm text-slate-800 placeholder-slate-400 focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition-colors"
                />
                {searchInputValue && (
                  <button
                    type="button"
                    onClick={handleClearSearch}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-900 p-1 rounded-lg transition-colors"
                    title="Xóa tìm kiếm"
                  >
                    <X size={16} />
                  </button>
                )}
              </div>

              <button
                type="submit"
                className="px-5 py-3 bg-emerald-500 hover:bg-emerald-600 text-white rounded-2xl text-sm font-semibold transition-colors flex items-center gap-2 shadow-md shadow-emerald-500/20 flex-shrink-0"
              >
                <Search size={16} />
                <span className="hidden sm:inline">Tìm kiếm</span>
              </button>
            </form>

            {/* Category Filter Pills */}
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
                <Filter size={14} />
                <span>Nhóm thực phẩm:</span>
                {selectedCategory && (
                  <span className="text-emerald-600 font-semibold">
                    ({categoryDisplayNames[selectedCategory] || selectedCategory})
                  </span>
                )}
              </div>

              <div className="flex items-center gap-2 overflow-x-auto pb-2 scrollbar-thin scrollbar-thumb-gray-800">
                <button
                  type="button"
                  onClick={() => handleCategorySelect('')}
                  className={`px-3.5 py-1.5 rounded-xl text-xs font-medium transition-all flex-shrink-0 ${
                    selectedCategory === ''
                      ? 'bg-emerald-500 text-white shadow-sm shadow-emerald-500/30'
                      : 'bg-slate-50 text-slate-600 hover:text-slate-900 hover:bg-slate-100 border border-slate-200'
                  }`}
                >
                  Tất cả
                </button>

                {categories.map((cat) => {
                  const isSelected = selectedCategory === cat;
                  const label = categoryDisplayNames[cat] || cat;

                  return (
                    <button
                      key={cat}
                      type="button"
                      onClick={() => handleCategorySelect(cat)}
                      className={`px-3.5 py-1.5 rounded-xl text-xs font-medium transition-all flex-shrink-0 ${
                        isSelected
                          ? 'bg-emerald-500 text-white shadow-sm shadow-emerald-500/30'
                          : 'bg-slate-50 text-slate-600 hover:text-slate-900 hover:bg-slate-100 border border-slate-200'
                      }`}
                    >
                      {label}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-2xl flex items-center justify-between gap-4 text-sm text-red-600">
            <div className="flex items-center gap-2">
              <AlertCircle size={18} className="flex-shrink-0" />
              <span>{error}</span>
            </div>
            <button
              onClick={() => setRetryTrigger((prev) => prev + 1)}
              className="px-3 py-1 bg-red-500/20 hover:bg-red-500/30 rounded-lg text-xs font-semibold text-red-600 transition-colors"
            >
              Thử lại
            </button>
          </div>
        )}

        {/* Results Header / Summary */}
        <div className="flex items-center justify-between text-xs text-slate-500 px-1">
          <div>
            {isLoading ? (
              <span>Đang tìm nạp danh sách thực phẩm...</span>
            ) : total > 0 ? (
              <span>
                Hiển thị <strong className="text-slate-700">{startIndex} - {endIndex}</strong> trên tổng số{' '}
                <strong className="text-slate-700">{total.toLocaleString('vi-VN')}</strong> món ăn
                {activeSearch && <span> cho từ khóa &quot;<span className="text-emerald-600">{activeSearch}</span>&quot;</span>}
              </span>
            ) : (
              <span>Không có kết quả</span>
            )}
          </div>

          {(activeSearch || selectedCategory) && (
            <button
              onClick={handleResetFilters}
              className="text-xs text-emerald-600 hover:text-emerald-600 underline underline-offset-4"
            >
              Đặt lại bộ lọc
            </button>
          )}
        </div>

        {/* Loading Skeletons */}
        {isLoading && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {[...Array(8)].map((_, i) => (
              <div
                key={i}
                className="p-5 bg-white border border-slate-200 rounded-3xl animate-pulse space-y-4"
              >
                <div className="flex items-center gap-3">
                  <div className="w-11 h-11 bg-slate-100 rounded-2xl"></div>
                  <div className="space-y-2 flex-1">
                    <div className="h-4 bg-slate-100 rounded w-3/4"></div>
                    <div className="h-3 bg-slate-100 rounded w-1/2"></div>
                  </div>
                </div>
                <div className="h-14 bg-slate-50/60 rounded-xl"></div>
              </div>
            ))}
          </div>
        )}

        {/* Empty State */}
        {!isLoading && !error && foods.length === 0 && (
          <div className="p-12 bg-white border border-slate-200 rounded-3xl text-center space-y-4">
            <div className="w-14 h-14 rounded-2xl bg-slate-100/80 text-slate-500 flex items-center justify-center mx-auto border border-slate-200/60">
              <Search size={26} />
            </div>
            <div className="space-y-1">
              <h2 className="text-lg font-bold text-slate-800">Không tìm thấy thực phẩm phù hợp</h2>
              <p className="text-sm text-slate-500 max-w-md mx-auto leading-relaxed">
                {activeSearch
                  ? `Không tìm thấy món ăn nào khớp với từ khóa "${activeSearch}". Vui lòng thử tìm với từ khóa khác.`
                  : 'Không có thực phẩm nào trong nhóm đã chọn.'}
              </p>
            </div>
            <button
              onClick={handleResetFilters}
              className="inline-flex items-center gap-2 px-4 py-2 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl text-xs font-semibold transition-colors shadow-md shadow-emerald-500/20"
            >
              <RefreshCw size={14} />
              <span>Xem tất cả thực phẩm</span>
            </button>
          </div>
        )}

        {/* Foods Grid */}
        {!isLoading && !error && foods.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {foods.map((food) => {
              const calories = Math.round(Number(food.calories_per_100g || 0));
              const protein = +(Number(food.protein_per_100g || 0)).toFixed(1);
              const carbs = +(Number(food.carbs_per_100g || 0)).toFixed(1);
              const fat = +(Number(food.fat_per_100g || 0)).toFixed(1);
              const categoryLabel = categoryDisplayNames[food.category] || food.category;

              return (
                <Link
                  key={food.food_id}
                  to={`/foods/${food.food_id}`}
                  className="group flex flex-col justify-between p-5 bg-white border border-slate-200/90 rounded-3xl hover:border-emerald-500/50 hover:bg-slate-50 transition-all shadow-sm hover:shadow-lg hover:shadow-emerald-500/5"
                >
                  <div className="space-y-3">
                    {/* Top: Icon + Name */}
                    <div className="flex items-start gap-3">
                      <FoodThumb
                        name={food.name_vi}
                        category={food.category}
                        imageUrl={food.image_url}
                        className="h-12 w-12 rounded-2xl text-2xl group-hover:scale-105 transition-transform"
                      />
                      <div className="min-w-0 flex-1">
                        <h2 className="text-sm font-bold text-slate-800 group-hover:text-emerald-600 transition-colors line-clamp-1">
                          {food.name_vi}
                        </h2>
                        {food.name_en && food.name_en !== food.name_vi && (
                          <p className="text-xs text-slate-500 truncate mt-0.5">
                            {food.name_en}
                          </p>
                        )}
                      </div>
                    </div>

                    {/* Category & Verification Badge */}
                    <div className="flex items-center gap-1.5 flex-wrap">
                      <span className="px-2.5 py-0.5 rounded-full text-[11px] font-medium bg-slate-100 text-slate-600 border border-slate-200/60">
                        {categoryLabel}
                      </span>
                      {food.is_verified && (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/15 text-emerald-600 border border-emerald-500/30">
                          <CheckCircle size={10} />
                          <span>Kiểm định</span>
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Nutrition Summary (per 100g) */}
                  <div className="mt-4 pt-3.5 border-t border-slate-200/80 space-y-2">
                    <div className="flex items-baseline justify-between">
                      <span className="text-xs text-slate-500">Năng lượng / 100g</span>
                      <div className="flex items-center gap-1 text-amber-700 font-bold text-sm">
                        <Flame size={14} />
                        <span>{calories.toLocaleString('vi-VN')}</span>
                        <span className="text-[11px] font-normal text-slate-500">kcal</span>
                      </div>
                    </div>

                    {/* Macro pill summary */}
                    <div className="grid grid-cols-3 gap-1.5 text-center text-[11px]">
                      <div className="py-1 px-1.5 rounded-lg bg-slate-50/60 border border-slate-200 text-slate-600">
                        <span className="text-slate-500 block text-[9px] uppercase font-semibold">Đạm</span>
                        <strong className="text-slate-800">{protein}g</strong>
                      </div>
                      <div className="py-1 px-1.5 rounded-lg bg-slate-50/60 border border-slate-200 text-slate-600">
                        <span className="text-slate-500 block text-[9px] uppercase font-semibold">Carbs</span>
                        <strong className="text-slate-800">{carbs}g</strong>
                      </div>
                      <div className="py-1 px-1.5 rounded-lg bg-slate-50/60 border border-slate-200 text-slate-600">
                        <span className="text-slate-500 block text-[9px] uppercase font-semibold">Béo</span>
                        <strong className="text-slate-800">{fat}g</strong>
                      </div>
                    </div>

                    <div className="pt-1 flex items-center justify-end text-[11px] font-medium text-emerald-600/90 group-hover:text-emerald-600">
                      <span>Xem chi tiết</span>
                      <ArrowRight size={12} className="ml-1 group-hover:translate-x-0.5 transition-transform" />
                    </div>
                  </div>
                </Link>
              );
            })}
          </div>
        )}

        {/* Pagination Controls */}
        {!isLoading && !error && totalPages > 1 && (
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4 p-4 bg-white border border-slate-200 rounded-3xl">
            <div className="text-xs text-slate-500">
              Trang <strong className="text-slate-800">{page}</strong> trên tổng số{' '}
              <strong className="text-slate-800">{totalPages}</strong> trang
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page <= 1}
                className="flex items-center gap-1 px-3 py-2 bg-slate-50 border border-slate-200/80 rounded-xl text-xs font-medium text-slate-600 hover:text-slate-900 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
              >
                <ChevronLeft size={14} />
                <span>Trang trước</span>
              </button>

              <span className="px-3 py-1.5 text-xs font-bold text-emerald-600 bg-emerald-500/10 border border-emerald-500/20 rounded-xl">
                {page}
              </span>

              <button
                type="button"
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                disabled={page >= totalPages}
                className="flex items-center gap-1 px-3 py-2 bg-slate-50 border border-slate-200/80 rounded-xl text-xs font-medium text-slate-600 hover:text-slate-900 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
              >
                <span>Trang sau</span>
                <ChevronRight size={14} />
              </button>
            </div>
          </div>
        )}
      </div>
    </PageTransition>
  );
};

export default FoodsPage;
