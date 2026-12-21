import React, { useState, useEffect } from 'react';
import {
  ChefHat,
  Search,
  X,
  Clock,
  Flame,
  Users,
  CheckCircle,
  AlertCircle,
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  RefreshCw,
  Sparkles,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import PageTransition from '../components/PageTransition';
import { listRecipesApi, searchRecipesApi, listRecipeCategoriesApi } from '../api/recipeApi';
import { getApiErrorMessage } from '../api/httpClient';

const difficultyConfig = {
  easy: { label: 'Dễ', color: 'text-emerald-600 bg-emerald-500/15 border-emerald-500/30' },
  medium: { label: 'Trung bình', color: 'text-amber-700 bg-amber-500/15 border-amber-500/30' },
  hard: { label: 'Khó', color: 'text-rose-600 bg-rose-500/15 border-rose-500/30' },
};

const categoryDisplayNames = {
  'High Protein': 'Giàu Đạm (High Protein)',
  'Low Carb': 'Ít Tinh Bột (Low Carb)',
  'Detox': 'Thanh Lọc (Detox)',
  'Lunch/Dinner': 'Bữa Chính (Lunch/Dinner)',
  'Other': 'Món Khác (Other)',
};

const PAGE_SIZE = 12;

const RecipesPage = () => {
  // Filter state
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [selectedDifficulty, setSelectedDifficulty] = useState('');
  const [searchInputValue, setSearchInputValue] = useState('');
  const [activeSearch, setActiveSearch] = useState('');

  // Pagination & Data state
  const [recipes, setRecipes] = useState([]);
  const [page, setPage] = useState(1);
  const [hasNextPage, setHasNextPage] = useState(false);

  // Status state
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [retryTrigger, setRetryTrigger] = useState(0);

  // Load distinct categories on mount
  useEffect(() => {
    let isMounted = true;
    const fetchCategories = async () => {
      try {
        const cats = await listRecipeCategoriesApi();
        if (isMounted && Array.isArray(cats)) {
          setCategories(cats);
        }
      } catch {
        // Non-critical, list still works without category filter
      }
    };
    fetchCategories();
    return () => {
      isMounted = false;
    };
  }, []);

  // Fetch recipes whenever filters, page, or retry changes
  useEffect(() => {
    let isMounted = true;

    const fetchRecipesData = async () => {
      setIsLoading(true);
      setError(null);

      try {
        if (activeSearch.trim()) {
          // Search mode: backend fuzzy search returns ranked matches array
          // Client-side windowing over the search result set
          const searchResults = await searchRecipesApi(activeSearch.trim(), { limit: 50 });
          if (!isMounted) return;

          const resultsArray = Array.isArray(searchResults) ? searchResults : [];
          const startIdx = (page - 1) * PAGE_SIZE;
          const paginated = resultsArray.slice(startIdx, startIdx + PAGE_SIZE);

          setRecipes(paginated);
          setHasNextPage(startIdx + PAGE_SIZE < resultsArray.length);
        } else {
          // Normal catalog: backend skip/limit pagination
          const skip = (page - 1) * PAGE_SIZE;
          const result = await listRecipesApi({
            skip,
            limit: PAGE_SIZE,
            category: selectedCategory || undefined,
            difficulty: selectedDifficulty || undefined,
          });

          if (!isMounted) return;

          const resultsArray = Array.isArray(result) ? result : [];
          setRecipes(resultsArray);
          // If returned items count equals PAGE_SIZE, there may be more items
          setHasNextPage(resultsArray.length === PAGE_SIZE);
        }
      } catch (err) {
        if (!isMounted) return;
        setError(getApiErrorMessage(err, 'Không thể tải danh sách công thức. Vui lòng thử lại.'));
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    fetchRecipesData();

    return () => {
      isMounted = false;
    };
  }, [page, activeSearch, selectedCategory, selectedDifficulty, retryTrigger]);

  // Search submission
  const handleSearchSubmit = (e) => {
    e.preventDefault();
    const query = searchInputValue.trim();
    setActiveSearch(query);
    setPage(1);
  };

  // Clear search
  const handleClearSearch = () => {
    setSearchInputValue('');
    setActiveSearch('');
    setPage(1);
  };

  // Reset all filters
  const handleResetFilters = () => {
    setSearchInputValue('');
    setActiveSearch('');
    setSelectedCategory('');
    setSelectedDifficulty('');
    setPage(1);
  };

  return (
    <PageTransition>
      <div className="space-y-8 animate-fadeIn">
        {/* Page Header Banner */}
        <div className="p-6 sm:p-8 bg-white/90 border border-slate-200/90 rounded-3xl backdrop-blur-sm shadow-xl">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
            <div className="space-y-2">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-600 border border-emerald-500/20">
                <ChefHat size={14} />
                <span>Kho công thức ẩm thực chuẩn hóa</span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                Công thức Món ăn
              </h1>
              <p className="text-sm text-slate-500 max-w-2xl leading-relaxed">
                Khám phá các công thức dinh dưỡng chuẩn Việt, được tính toán calo và đa lượng chuẩn xác theo từng khẩu phần ăn.
              </p>
            </div>

            {/* Quick Badge */}
            <div className="flex items-center gap-3 p-3.5 bg-slate-50/60 rounded-2xl border border-slate-200/80 self-start md:self-center">
              <div className="w-10 h-10 rounded-xl bg-emerald-500/10 text-emerald-600 flex items-center justify-center font-bold">
                <Sparkles size={20} />
              </div>
              <div>
                <span className="text-xs text-slate-500 block">Dinh dưỡng món ăn</span>
                <span className="text-sm font-bold text-slate-800">
                  Tính theo khẩu phần (Per serving)
                </span>
              </div>
            </div>
          </div>

          {/* Search Input & Action Bar */}
          <div className="mt-6 pt-6 border-t border-slate-200/80 space-y-4">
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
                  placeholder="Tìm công thức món ăn (vd: Phở bò, Bánh mì, Cơm tấm, Bún chả)..."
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

            {/* Filter Pills: Category & Difficulty */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-2">
              {/* Category Filter Pills */}
              <div className="flex items-center gap-1.5 overflow-x-auto pb-1 sm:pb-0 scrollbar-none">
                <button
                  type="button"
                  onClick={() => {
                    setSelectedCategory('');
                    setPage(1);
                  }}
                  className={`px-3 py-1.5 rounded-xl text-xs font-medium whitespace-nowrap transition-colors ${
                    !selectedCategory
                      ? 'bg-emerald-500 text-white shadow-sm shadow-emerald-500/30'
                      : 'bg-slate-100/80 text-slate-500 hover:text-slate-900 hover:bg-slate-100'
                  }`}
                >
                  Tất cả danh mục
                </button>

                {categories.map((cat) => (
                  <button
                    key={cat}
                    type="button"
                    onClick={() => {
                      setSelectedCategory(cat);
                      setPage(1);
                    }}
                    className={`px-3 py-1.5 rounded-xl text-xs font-medium whitespace-nowrap transition-colors ${
                      selectedCategory === cat
                        ? 'bg-emerald-500 text-white shadow-sm shadow-emerald-500/30'
                        : 'bg-slate-100/80 text-slate-500 hover:text-slate-900 hover:bg-slate-100'
                    }`}
                  >
                    {categoryDisplayNames[cat] || cat}
                  </button>
                ))}
              </div>

              {/* Difficulty Dropdown / Filter (only in catalog mode) */}
              {!activeSearch && (
                <div className="flex items-center gap-2 flex-shrink-0 self-start sm:self-auto">
                  <span className="text-xs text-slate-500">Độ khó:</span>
                  <select
                    value={selectedDifficulty}
                    onChange={(e) => {
                      setSelectedDifficulty(e.target.value);
                      setPage(1);
                    }}
                    className="px-3 py-1.5 bg-slate-50 border border-slate-200/80 rounded-xl text-xs font-medium text-slate-800 focus:outline-none focus:border-emerald-500 cursor-pointer"
                  >
                    <option value="">Tất cả độ khó</option>
                    <option value="easy">Dễ</option>
                    <option value="medium">Trung bình</option>
                    <option value="hard">Khó</option>
                  </select>
                </div>
              )}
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
              type="button"
              onClick={() => setRetryTrigger((prev) => prev + 1)}
              className="px-3 py-1 bg-red-500/20 hover:bg-red-500/30 rounded-lg text-xs font-semibold text-red-600 transition-colors"
            >
              Thử lại
            </button>
          </div>
        )}

        {/* Status Indicator / Active Filter Info */}
        <div className="flex items-center justify-between text-xs text-slate-500 px-1">
          <div>
            {isLoading ? (
              <span>Đang tìm nạp danh sách công thức...</span>
            ) : recipes.length > 0 ? (
              <span>
                Hiển thị <strong className="text-slate-700">{recipes.length}</strong> món ăn trên trang hiện tại
                {activeSearch && <span> cho từ khóa &quot;<span className="text-emerald-600">{activeSearch}</span>&quot;</span>}
                {selectedCategory && <span> thuộc danh mục &quot;<span className="text-emerald-600">{categoryDisplayNames[selectedCategory] || selectedCategory}</span>&quot;</span>}
              </span>
            ) : (
              <span>Không có kết quả</span>
            )}
          </div>

          {(activeSearch || selectedCategory || selectedDifficulty) && (
            <button
              type="button"
              onClick={handleResetFilters}
              className="text-xs text-emerald-600 hover:text-emerald-600 underline underline-offset-4"
            >
              Xóa bộ lọc
            </button>
          )}
        </div>

        {/* Loading Skeletons */}
        {isLoading && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {Array.from({ length: 6 }).map((_, idx) => (
              <div
                key={idx}
                className="p-5 bg-white border border-slate-200 rounded-3xl animate-pulse space-y-4"
              >
                <div className="h-32 bg-slate-100/70 rounded-2xl flex items-center justify-center">
                  <div className="w-12 h-12 rounded-2xl bg-slate-200/50" />
                </div>
                <div className="space-y-2">
                  <div className="h-5 bg-slate-100 rounded-lg w-3/4" />
                  <div className="h-4 bg-slate-100/60 rounded-lg w-1/2" />
                </div>
                <div className="pt-3 border-t border-slate-200 flex justify-between">
                  <div className="h-4 bg-slate-100 rounded w-1/3" />
                  <div className="h-4 bg-slate-100 rounded w-1/4" />
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Empty State */}
        {!isLoading && !error && recipes.length === 0 && (
          <div className="p-12 text-center bg-white border border-slate-200 rounded-3xl space-y-4">
            <div className="w-14 h-14 rounded-2xl bg-slate-100/80 text-slate-500 flex items-center justify-center mx-auto border border-slate-200/60">
              <ChefHat size={26} />
            </div>
            <div className="space-y-1">
              <h2 className="text-lg font-bold text-slate-800">Không tìm thấy công thức phù hợp</h2>
              <p className="text-sm text-slate-500 max-w-md mx-auto leading-relaxed">
                {activeSearch
                  ? `Không có công thức nào khớp với từ khóa "${activeSearch}". Bạn hãy thử tìm với từ khóa khác.`
                  : 'Hiện chưa có món ăn nào trong nhóm bộ lọc đã chọn.'}
              </p>
            </div>
            <button
              type="button"
              onClick={handleResetFilters}
              className="inline-flex items-center gap-2 px-4 py-2 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl text-xs font-semibold transition-colors shadow-md shadow-emerald-500/20"
            >
              <RefreshCw size={14} />
              <span>Xem tất cả công thức</span>
            </button>
          </div>
        )}

        {/* Recipes Grid */}
        {!isLoading && !error && recipes.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {recipes.map((recipe) => {
              const calories = Math.round(Number(recipe.calories_per_serving || 0));
              const protein = +(Number(recipe.protein_per_serving || 0)).toFixed(1);
              const carbs = +(Number(recipe.carbs_per_serving || 0)).toFixed(1);
              const fat = +(Number(recipe.fat_per_serving || 0)).toFixed(1);

              const totalMinutes = (recipe.prep_time_minutes || 0) + (recipe.cook_time_minutes || 0);
              const diffInfo = difficultyConfig[recipe.difficulty_level] || {
                label: 'Chuẩn',
                color: 'text-slate-500 bg-slate-100 border-slate-200',
              };

              return (
                <Link
                  key={recipe.recipe_id}
                  to={`/recipes/${recipe.recipe_id}`}
                  className="group flex flex-col justify-between p-5 bg-white border border-slate-200/90 rounded-3xl hover:border-emerald-500/50 hover:bg-slate-50 transition-all shadow-sm hover:shadow-lg hover:shadow-emerald-500/5"
                >
                  <div className="space-y-3.5">
                    {/* Visual Card Banner with Icon Fallback */}
                    <div className="relative h-28 w-full rounded-2xl bg-gradient-to-br from-white to-slate-50 border border-slate-200 flex items-center justify-center overflow-hidden">
                      {recipe.image_url ? (
                        <img
                          src={recipe.image_url}
                          alt={recipe.name_vi}
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                        />
                      ) : (
                        <div className="flex flex-col items-center gap-1.5 text-emerald-600/70 group-hover:text-emerald-600 group-hover:scale-110 transition-all">
                          <ChefHat size={32} />
                          <span className="text-[10px] text-slate-500 uppercase tracking-wider font-semibold">
                            {recipe.category || 'Món ăn'}
                          </span>
                        </div>
                      )}

                      {/* Difficulty Pill (Top-Right) */}
                      {recipe.difficulty_level && (
                        <span
                          className={`absolute top-2.5 right-2.5 px-2 py-0.5 rounded-lg text-[10px] font-bold border ${diffInfo.color}`}
                        >
                          {diffInfo.label}
                        </span>
                      )}

                      {/* Verification Pill (Top-Left) */}
                      {recipe.is_verified && (
                        <span className="absolute top-2.5 left-2.5 inline-flex items-center gap-1 px-2 py-0.5 rounded-lg text-[10px] font-semibold bg-emerald-500/20 text-emerald-600 border border-emerald-500/40 backdrop-blur-xs">
                          <CheckCircle size={10} />
                          <span>Kiểm định</span>
                        </span>
                      )}
                    </div>

                    {/* Dish Title & English Subtitle */}
                    <div className="space-y-0.5">
                      <h2 className="text-base font-bold text-slate-800 group-hover:text-emerald-600 transition-colors line-clamp-1">
                        {recipe.name_vi}
                      </h2>
                      {recipe.name_en && recipe.name_en !== recipe.name_vi && (
                        <p className="text-xs text-slate-500 truncate">
                          {recipe.name_en}
                        </p>
                      )}
                    </div>

                    {/* Meta info: Cooking Time & Servings */}
                    <div className="flex items-center gap-3 text-xs text-slate-500">
                      {totalMinutes > 0 && (
                        <div className="flex items-center gap-1">
                          <Clock size={13} className="text-slate-500" />
                          <span>{totalMinutes} phút</span>
                        </div>
                      )}
                      <div className="flex items-center gap-1">
                        <Users size={13} className="text-slate-500" />
                        <span>{recipe.servings || 1} phần</span>
                      </div>
                    </div>
                  </div>

                  {/* Nutrition per Serving Footer */}
                  <div className="mt-4 pt-3.5 border-t border-slate-200/80 space-y-2.5">
                    <div className="flex items-baseline justify-between">
                      <span className="text-[11px] text-slate-500">Năng lượng / khẩu phần</span>
                      <div className="flex items-center gap-1 text-amber-700 font-bold text-sm">
                        <Flame size={14} />
                        <span>{calories.toLocaleString('vi-VN')}</span>
                        <span className="text-[10px] font-normal text-slate-500">kcal</span>
                      </div>
                    </div>

                    {/* Macro pills */}
                    <div className="grid grid-cols-3 gap-1.5 text-center text-[11px]">
                      <div className="py-1 px-1 rounded-lg bg-slate-50/60 border border-slate-200 text-slate-600">
                        <span className="text-slate-500 block text-[9px] uppercase font-semibold">Đạm</span>
                        <strong className="text-slate-800">{protein}g</strong>
                      </div>
                      <div className="py-1 px-1 rounded-lg bg-slate-50/60 border border-slate-200 text-slate-600">
                        <span className="text-slate-500 block text-[9px] uppercase font-semibold">Carbs</span>
                        <strong className="text-slate-800">{carbs}g</strong>
                      </div>
                      <div className="py-1 px-1 rounded-lg bg-slate-50/60 border border-slate-200 text-slate-600">
                        <span className="text-slate-500 block text-[9px] uppercase font-semibold">Béo</span>
                        <strong className="text-slate-800">{fat}g</strong>
                      </div>
                    </div>

                    <div className="pt-1 flex items-center justify-end text-[11px] font-medium text-emerald-600/90 group-hover:text-emerald-600">
                      <span>Xem công thức chi tiết</span>
                      <ArrowRight size={12} className="ml-1 group-hover:translate-x-0.5 transition-transform" />
                    </div>
                  </div>
                </Link>
              );
            })}
          </div>
        )}

        {/* Pagination Controls */}
        {!isLoading && !error && recipes.length > 0 && (page > 1 || hasNextPage) && (
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4 p-4 bg-white border border-slate-200 rounded-3xl">
            <div className="text-xs text-slate-500">
              Đang ở <strong className="text-slate-800">Trang {page}</strong>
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
                onClick={() => setPage((p) => p + 1)}
                disabled={!hasNextPage}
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

export default RecipesPage;
