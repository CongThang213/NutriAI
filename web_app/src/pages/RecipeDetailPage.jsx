import React, { useState, useEffect } from 'react';
import {
  ChefHat,
  ArrowLeft,
  Clock,
  Flame,
  Users,
  CheckCircle,
  AlertCircle,
  Heart,
  Scale,
  Utensils,
  Plus,
  Minus,
  Sparkles,
} from 'lucide-react';
import { Link, useParams } from 'react-router-dom';
import PageTransition from '../components/PageTransition';
import {
  getRecipeDetailApi,
  addRecipeFavoriteApi,
  removeRecipeFavoriteApi,
} from '../api/recipeApi';
import { getApiErrorMessage } from '../api/httpClient';

const difficultyConfig = {
  easy: { label: 'Dễ làm', color: 'text-emerald-600 bg-emerald-500/15 border-emerald-500/30' },
  medium: { label: 'Trung bình', color: 'text-amber-700 bg-amber-500/15 border-amber-500/30' },
  hard: { label: 'Độ khó cao', color: 'text-rose-600 bg-rose-500/15 border-rose-500/30' },
};

const categoryDisplayNames = {
  'High Protein': 'Giàu Đạm (High Protein)',
  'Low Carb': 'Ít Tinh Bột (Low Carb)',
  'Detox': 'Thanh Lọc (Detox)',
  'Lunch/Dinner': 'Bữa Chính (Lunch/Dinner)',
  'Other': 'Món Khác',
};

const RecipeDetailPage = () => {
  const { id } = useParams();

  // Data state
  const [recipe, setRecipe] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isNotFound, setIsNotFound] = useState(false);
  const [retryTrigger, setRetryTrigger] = useState(0);

  // Serving Scaler state (default to 1, updated once recipe is fetched)
  const [servingsScale, setServingsScale] = useState(1);

  // Favorite state
  const [isFavorited, setIsFavorited] = useState(false);
  const [favoriteCount, setFavoriteCount] = useState(0);
  const [isFavoriting, setIsFavoriting] = useState(false);

  // Fetch recipe detail
  useEffect(() => {
    let isMounted = true;

    const fetchDetail = async () => {
      setIsLoading(true);
      setError(null);
      setIsNotFound(false);

      try {
        const data = await getRecipeDetailApi(id);
        if (!isMounted) return;

        setRecipe(data);
        setIsFavorited(Boolean(data?.is_favorited));
        setFavoriteCount(Number(data?.favorite_count || 0));

        // Initialize serving scale with recipe's default servings (clamped 1-10)
        const defaultServings = Math.max(1, Math.min(10, Number(data?.servings || 1)));
        setServingsScale(defaultServings);
      } catch (err) {
        if (!isMounted) return;
        if (err?.response?.status === 404 || err?.response?.status === 400) {
          setIsNotFound(true);
        } else {
          setError(getApiErrorMessage(err, 'Không thể tải thông tin công thức. Vui lòng thử lại.'));
        }
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    fetchDetail();

    return () => {
      isMounted = false;
    };
  }, [id, retryTrigger]);

  // Handle favorite toggle
  const handleToggleFavorite = async () => {
    if (isFavoriting || !recipe) return;

    setIsFavoriting(true);
    const currentlyFavorited = isFavorited;

    // Optimistic state update
    setIsFavorited(!currentlyFavorited);
    setFavoriteCount((prev) => (currentlyFavorited ? Math.max(0, prev - 1) : prev + 1));

    try {
      if (currentlyFavorited) {
        await removeRecipeFavoriteApi(recipe.recipe_id);
      } else {
        await addRecipeFavoriteApi(recipe.recipe_id);
      }
    } catch (err) {
      // If 409 conflict on add, user already has it in favorites -> keep as favorited
      if (!currentlyFavorited && err?.response?.status === 409) {
        setIsFavorited(true);
      } else {
        // Rollback state on unexpected failure
        setIsFavorited(currentlyFavorited);
        setFavoriteCount((prev) => (currentlyFavorited ? prev + 1 : Math.max(0, prev - 1)));
      }
    } finally {
      setIsFavoriting(false);
    }
  };

  // Safe nutrition parsing per serving
  const baseCalories = Number(recipe?.calories_per_serving || 0);
  const baseProtein = Number(recipe?.protein_per_serving || 0);
  const baseCarbs = Number(recipe?.carbs_per_serving || 0);
  const baseFat = Number(recipe?.fat_per_serving || 0);

  // Scaled nutrition based on chosen servings
  const totalCalories = Math.round(baseCalories * servingsScale);
  const totalProtein = +(baseProtein * servingsScale).toFixed(1);
  const totalCarbs = +(baseCarbs * servingsScale).toFixed(1);
  const totalFat = +(baseFat * servingsScale).toFixed(1);

  // Macro distribution %
  const totalMacroGrams = totalProtein + totalCarbs + totalFat;
  const proteinPct = totalMacroGrams > 0 ? Math.round((totalProtein / totalMacroGrams) * 100) : 0;
  const carbsPct = totalMacroGrams > 0 ? Math.round((totalCarbs / totalMacroGrams) * 100) : 0;
  const fatPct = totalMacroGrams > 0 ? Math.max(0, 100 - proteinPct - carbsPct) : 0;

  // Recipe baseline servings for scaling ingredients
  const baselineServings = Math.max(1, Number(recipe?.servings || 1));
  const ingredientRatio = servingsScale / baselineServings;

  // Sorted ingredients
  const ingredients = Array.isArray(recipe?.ingredients)
    ? [...recipe.ingredients].sort((a, b) => (a.order_index || 0) - (b.order_index || 0))
    : [];

  const totalMinutes = (recipe?.prep_time_minutes || 0) + (recipe?.cook_time_minutes || 0);
  const diffInfo = difficultyConfig[recipe?.difficulty_level] || {
    label: 'Chuẩn',
    color: 'text-slate-500 bg-slate-100 border-slate-200',
  };

  return (
    <PageTransition>
      <div className="space-y-6 animate-fadeIn max-w-5xl mx-auto">
        {/* Back Navigation */}
        <div>
          <Link
            to="/recipes"
            className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-emerald-600 transition-colors"
          >
            <ArrowLeft size={16} />
            <span>Quay lại Danh sách Công thức</span>
          </Link>
        </div>

        {/* Loading Skeleton */}
        {isLoading && (
          <div className="space-y-6 animate-pulse">
            <div className="p-8 bg-white border border-slate-200 rounded-3xl space-y-4">
              <div className="h-6 w-32 bg-slate-100 rounded-full" />
              <div className="h-10 w-72 bg-slate-100 rounded-xl" />
              <div className="h-4 w-96 bg-slate-100 rounded" />
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              {Array.from({ length: 4 }).map((_, i) => (
                <div key={i} className="h-28 bg-white border border-slate-200 rounded-2xl" />
              ))}
            </div>
          </div>
        )}

        {/* 404 Not Found State */}
        {!isLoading && isNotFound && (
          <div className="p-12 text-center bg-white border border-slate-200 rounded-3xl space-y-4">
            <div className="w-16 h-16 rounded-2xl bg-slate-100 text-slate-500 flex items-center justify-center mx-auto border border-slate-200/60">
              <ChefHat size={32} />
            </div>
            <div className="space-y-1">
              <h2 className="text-xl font-bold text-slate-800">Không tìm thấy công thức</h2>
              <p className="text-sm text-slate-500 max-w-md mx-auto">
                Công thức này không tồn tại hoặc đã được gỡ bỏ khỏi hệ thống.
              </p>
            </div>
            <Link
              to="/recipes"
              className="inline-flex items-center gap-2 px-4 py-2 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl text-xs font-semibold transition-colors"
            >
              <ArrowLeft size={14} />
              <span>Về danh sách công thức</span>
            </Link>
          </div>
        )}

        {/* General Error State */}
        {!isLoading && !isNotFound && error && (
          <div className="p-6 bg-red-500/10 border border-red-500/20 rounded-3xl flex flex-col sm:flex-row items-center justify-between gap-4 text-red-600">
            <div className="flex items-center gap-3">
              <AlertCircle size={22} className="flex-shrink-0" />
              <span className="text-sm">{error}</span>
            </div>
            <button
              type="button"
              onClick={() => setRetryTrigger((prev) => prev + 1)}
              className="px-4 py-2 bg-red-500/20 hover:bg-red-500/30 rounded-xl text-xs font-semibold text-red-600 transition-colors"
            >
              Thử lại
            </button>
          </div>
        )}

        {/* Loaded Recipe Detail Content */}
        {!isLoading && !isNotFound && !error && recipe && (
          <div className="space-y-8">
            {/* Hero Header Card */}
            <div className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl shadow-xl space-y-6">
              <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-6">
                <div className="space-y-3 flex-1">
                  {/* Badges row */}
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-600 border border-emerald-500/20">
                      {categoryDisplayNames[recipe.category] || recipe.category}
                    </span>

                    {recipe.difficulty_level && (
                      <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold border ${diffInfo.color}`}>
                        {diffInfo.label}
                      </span>
                    )}

                    {recipe.is_verified && (
                      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/20 text-emerald-600 border border-emerald-500/40">
                        <CheckCircle size={12} />
                        <span>Kiểm định</span>
                      </span>
                    )}
                  </div>

                  {/* Title & Description */}
                  <div>
                    <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {recipe.name_vi}
                    </h1>
                    {recipe.name_en && recipe.name_en !== recipe.name_vi && (
                      <p className="text-sm text-slate-500 mt-1 font-medium italic">
                        {recipe.name_en}
                      </p>
                    )}
                  </div>

                  {recipe.description && (
                    <p className="text-sm text-slate-600 leading-relaxed max-w-3xl">
                      {recipe.description}
                    </p>
                  )}

                  {/* Key metadata chips */}
                  <div className="flex items-center gap-4 pt-2 text-xs text-slate-500 flex-wrap">
                    {totalMinutes > 0 && (
                      <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200">
                        <Clock size={14} className="text-emerald-600" />
                        <span>
                          Chuẩn bị: <strong>{recipe.prep_time_minutes || 0}p</strong> • Nấu: <strong>{recipe.cook_time_minutes || 0}p</strong>
                        </span>
                      </div>
                    )}

                    <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200">
                      <Users size={14} className="text-emerald-600" />
                      <span>
                        Khẩu phần gốc: <strong>{recipe.servings || 1} người</strong>
                      </span>
                    </div>
                  </div>
                </div>

                {/* Right side: Favorite Button & Visual Avatar */}
                <div className="flex flex-row md:flex-col items-center md:items-end justify-between gap-4">
                  {/* Favorite Action Button */}
                  <button
                    type="button"
                    onClick={handleToggleFavorite}
                    disabled={isFavoriting}
                    className={`flex items-center gap-2 px-4 py-2.5 rounded-2xl text-xs font-bold border transition-all ${
                      isFavorited
                        ? 'bg-rose-500/20 text-rose-600 border-rose-500/40 hover:bg-rose-500/30'
                        : 'bg-slate-100/60 text-slate-600 border-slate-200 hover:text-slate-900 hover:bg-slate-100'
                    }`}
                    title={isFavorited ? 'Bỏ yêu thích' : 'Lưu vào danh sách yêu thích'}
                  >
                    <Heart
                      size={16}
                      className={isFavorited ? 'fill-rose-400 text-rose-600' : 'text-slate-500'}
                    />
                    <span>{isFavorited ? 'Đã yêu thích' : 'Yêu thích'}</span>
                    <span className="px-1.5 py-0.5 rounded-md bg-black/30 text-[10px] font-mono">
                      {favoriteCount}
                    </span>
                  </button>

                  {/* Visual Fallback / Image */}
                  <div className="w-24 h-24 sm:w-28 sm:h-28 rounded-2xl bg-gradient-to-br from-white to-slate-50 border border-slate-200 flex items-center justify-center overflow-hidden flex-shrink-0 shadow-inner">
                    {recipe.image_url ? (
                      <img
                        src={recipe.image_url}
                        alt={recipe.name_vi}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <ChefHat size={36} className="text-emerald-600/80" />
                    )}
                  </div>
                </div>
              </div>
            </div>

            {/* Nutrition Section & Interactive Serving Scaler */}
            <section className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl space-y-6 shadow-xl">
              {/* Header with Serving Scaler */}
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-200">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="p-2 rounded-xl bg-emerald-500/10 text-emerald-600">
                      <Scale size={18} />
                    </span>
                    <h2 className="text-lg font-bold text-slate-800">
                      Thông tin dinh dưỡng (trên mỗi khẩu phần)
                    </h2>
                  </div>
                  <p className="text-xs text-slate-500">
                    Định lượng chuẩn cho 1 người ăn • Tự động nhân tỷ lệ theo số khẩu phần bạn chọn
                  </p>
                </div>

                {/* Interactive Scaler Controls */}
                <div className="flex items-center gap-3 bg-slate-50 p-2 rounded-2xl border border-slate-200 self-start sm:self-auto">
                  <span className="text-xs text-slate-500 pl-2 font-medium">Khẩu phần ăn:</span>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => setServingsScale((s) => Math.max(1, s - 1))}
                      disabled={servingsScale <= 1}
                      className="w-7 h-7 rounded-xl bg-slate-100 hover:bg-slate-200 disabled:opacity-40 disabled:cursor-not-allowed text-slate-800 flex items-center justify-center transition-colors"
                      title="Giảm khẩu phần"
                    >
                      <Minus size={14} />
                    </button>

                    <span className="w-8 text-center text-sm font-bold text-emerald-600">
                      {servingsScale}
                    </span>

                    <button
                      type="button"
                      onClick={() => setServingsScale((s) => Math.min(10, s + 1))}
                      disabled={servingsScale >= 10}
                      className="w-7 h-7 rounded-xl bg-slate-100 hover:bg-slate-200 disabled:opacity-40 disabled:cursor-not-allowed text-slate-800 flex items-center justify-center transition-colors"
                      title="Tăng khẩu phần"
                    >
                      <Plus size={14} />
                    </button>
                  </div>
                </div>
              </div>

              {/* Nutrition Metric Cards (Calculated based on servingsScale) */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                {/* Calories Card */}
                <div className="p-5 bg-slate-50 border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Năng lượng</span>
                    <Flame size={16} className="text-amber-700" />
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-amber-700 tracking-tight">
                      {totalCalories.toLocaleString('vi-VN')}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">kcal</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">
                    {servingsScale === 1 ? 'cho 1 khẩu phần' : `tổng cho ${servingsScale} khẩu phần`}
                  </p>
                </div>

                {/* Protein Card */}
                <div className="p-5 bg-slate-50 border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Chất đạm (Protein)</span>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-600">
                      PRO
                    </span>
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {totalProtein}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">g</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">
                    {servingsScale === 1 ? 'cho 1 khẩu phần' : `tổng cho ${servingsScale} khẩu phần`}
                  </p>
                </div>

                {/* Carbs Card */}
                <div className="p-5 bg-slate-50 border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Tinh bột (Carbs)</span>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-blue-500/15 text-blue-600">
                      CHO
                    </span>
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {totalCarbs}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">g</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">
                    {servingsScale === 1 ? 'cho 1 khẩu phần' : `tổng cho ${servingsScale} khẩu phần`}
                  </p>
                </div>

                {/* Fat Card */}
                <div className="p-5 bg-slate-50 border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Chất béo (Fat)</span>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-purple-500/15 text-purple-600">
                      FAT
                    </span>
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {totalFat}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">g</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">
                    {servingsScale === 1 ? 'cho 1 khẩu phần' : `tổng cho ${servingsScale} khẩu phần`}
                  </p>
                </div>
              </div>

              {/* Macro Balance Bar */}
              {totalMacroGrams > 0 && (
                <div className="space-y-2 pt-2 border-t border-slate-200/80">
                  <div className="flex items-center justify-between text-xs text-slate-500">
                    <span>Tỷ lệ phân bổ đa lượng (Macro Distribution):</span>
                    <span className="font-semibold text-slate-600">
                      Đạm: {proteinPct}% • Carbs: {carbsPct}% • Béo: {fatPct}%
                    </span>
                  </div>
                  <div className="w-full h-2.5 rounded-full overflow-hidden bg-slate-100 flex">
                    <div
                      className="bg-emerald-500 h-full transition-all duration-300"
                      style={{ width: `${proteinPct}%` }}
                      title={`Đạm: ${proteinPct}%`}
                    />
                    <div
                      className="bg-blue-500 h-full transition-all duration-300"
                      style={{ width: `${carbsPct}%` }}
                      title={`Carbs: ${carbsPct}%`}
                    />
                    <div
                      className="bg-purple-500 h-full transition-all duration-300"
                      style={{ width: `${fatPct}%` }}
                      title={`Chất béo: ${fatPct}%`}
                    />
                  </div>
                </div>
              )}
            </section>

            {/* Ingredients Section */}
            <section className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl space-y-6 shadow-xl">
              <div className="flex items-center justify-between pb-4 border-b border-slate-200">
                <div className="flex items-center gap-2">
                  <div className="p-2 rounded-xl bg-emerald-500/10 text-emerald-600">
                    <Utensils size={18} />
                  </div>
                  <div>
                    <h2 className="text-lg font-bold text-slate-800">Nguyên liệu cần chuẩn bị</h2>
                    <p className="text-xs text-slate-500">
                      Định lượng tự động điều chỉnh cho {servingsScale} khẩu phần
                    </p>
                  </div>
                </div>
                <span className="text-xs text-slate-500 font-medium">
                  {ingredients.length} nguyên liệu
                </span>
              </div>

              {ingredients.length > 0 ? (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {ingredients.map((ing) => {
                    // Scale numeric quantity
                    const rawQty = parseFloat(ing.quantity);
                    const hasValidQty = !isNaN(rawQty) && rawQty > 0;
                    const scaledQty = hasValidQty
                      ? +(rawQty * ingredientRatio).toFixed(1)
                      : ing.quantity;

                    return (
                      <div
                        key={ing.ingredient_id || ing.order_index}
                        className="flex items-start justify-between p-3.5 bg-slate-50 border border-slate-200 rounded-2xl hover:border-slate-200 transition-colors"
                      >
                        <div className="space-y-0.5 min-w-0 pr-3">
                          <span className="text-sm font-semibold text-slate-800 block truncate">
                            {ing.ingredient_name}
                          </span>
                          {ing.notes && (
                            <span className="text-xs text-slate-500 block italic">
                              {ing.notes}
                            </span>
                          )}
                        </div>

                        <div className="text-right flex-shrink-0">
                          <span className="text-sm font-bold text-emerald-600">
                            {scaledQty}
                          </span>
                          <span className="text-xs text-slate-500 ml-1 font-medium">
                            {ing.unit}
                          </span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              ) : (
                <p className="text-sm text-slate-500 italic">
                  Chưa có danh sách nguyên liệu chi tiết cho công thức này.
                </p>
              )}
            </section>

            {/* Cooking Instructions Section */}
            <section className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl space-y-6 shadow-xl">
              <div className="flex items-center gap-2 pb-4 border-b border-slate-200">
                <div className="p-2 rounded-xl bg-emerald-500/10 text-emerald-600">
                  <Sparkles size={18} />
                </div>
                <div>
                  <h2 className="text-lg font-bold text-slate-800">Các bước thực hiện</h2>
                  <p className="text-xs text-slate-500">
                    Hướng dẫn chi tiết từng bước nấu món ăn hoàn chỉnh
                  </p>
                </div>
              </div>

              {/* Check if structured instruction steps exist */}
              {Array.isArray(recipe.instructions_steps) && recipe.instructions_steps.length > 0 ? (
                <div className="space-y-4">
                  {recipe.instructions_steps.map((stepItem, index) => {
                    const stepNumber = typeof stepItem === 'object' ? (stepItem.step || index + 1) : index + 1;
                    const stepText = typeof stepItem === 'object' ? stepItem.text : String(stepItem);

                    return (
                      <div
                        key={stepNumber}
                        className="flex items-start gap-4 p-4 bg-slate-50 border border-slate-200 rounded-2xl"
                      >
                        <div className="w-8 h-8 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-600 flex items-center justify-center font-bold text-sm flex-shrink-0">
                          {stepNumber}
                        </div>
                        <div className="flex-1 pt-1">
                          <p className="text-sm text-slate-700 leading-relaxed">
                            {stepText}
                          </p>
                        </div>
                      </div>
                    );
                  })}
                </div>
              ) : recipe.instructions ? (
                /* Fallback to plain text instructions */
                <div className="p-5 bg-slate-50 border border-slate-200 rounded-2xl text-sm text-slate-700 leading-relaxed whitespace-pre-line">
                  {recipe.instructions}
                </div>
              ) : (
                <p className="text-sm text-slate-500 italic">
                  Chưa có hướng dẫn thực hiện cho công thức này.
                </p>
              )}
            </section>
          </div>
        )}
      </div>
    </PageTransition>
  );
};

export default RecipeDetailPage;
