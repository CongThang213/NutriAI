import FoodThumb from '../components/FoodThumb';
import React, { useState, useEffect } from 'react';
import {
  ArrowLeft,
  Apple,
  Flame,
  Scale,
  CheckCircle,
  AlertCircle,
  RefreshCw,
  Calculator,
  Info,
  Tag,
} from 'lucide-react';
import { Link, useParams } from 'react-router-dom';
import PageTransition from '../components/PageTransition';
import { getFoodDetailApi } from '../api/foodApi';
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

const FoodDetailPage = () => {
  const { id } = useParams();

  // State
  const [food, setFood] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isNotFound, setIsNotFound] = useState(false);

  // Calculator state
  const [grams, setGrams] = useState(100);
  const [selectedServingId, setSelectedServingId] = useState(null);

  useEffect(() => {
    let isMounted = true;

    const fetchFoodDetail = async () => {
      setIsLoading(true);
      setError(null);
      setIsNotFound(false);

      try {
        const data = await getFoodDetailApi(id);
        if (!isMounted) return;

        setFood(data);

        // If food has default serving, select it
        const defaultServing = data?.servings?.find((s) => s.is_default) || data?.servings?.[0];
        if (defaultServing) {
          setGrams(Math.round(Number(defaultServing.serving_size_g || 100)));
          setSelectedServingId(defaultServing.serving_id);
        } else {
          setGrams(100);
          setSelectedServingId(null);
        }
      } catch (err) {
        if (!isMounted) return;
        if (err?.response?.status === 404) {
          setIsNotFound(true);
        } else {
          setError(getApiErrorMessage(err, 'Không thể tải chi tiết món ăn. Vui lòng thử lại.'));
        }
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    fetchFoodDetail();

    return () => {
      isMounted = false;
    };
  }, [id]);

  // Calculator logic (strictly clamped to 1–5000g)
  const parsedGrams = parseFloat(grams);
  const currentGrams = Number.isFinite(parsedGrams)
    ? Math.min(5000, Math.max(1, parsedGrams))
    : 100;
  const ratio = currentGrams / 100;

  const baselineCalories = Number(food?.calories_per_100g || 0);
  const baselineProtein = Number(food?.protein_per_100g || 0);
  const baselineCarbs = Number(food?.carbs_per_100g || 0);
  const baselineFat = Number(food?.fat_per_100g || 0);

  // Scaled nutrition values
  const calculatedCalories = Math.round(baselineCalories * ratio);
  const calculatedProtein = +(baselineProtein * ratio).toFixed(1);
  const calculatedCarbs = +(baselineCarbs * ratio).toFixed(1);
  const calculatedFat = +(baselineFat * ratio).toFixed(1);

  // Macro distribution %
  const totalMacroGrams = calculatedProtein + calculatedCarbs + calculatedFat;
  const proteinPct = totalMacroGrams > 0 ? Math.round((calculatedProtein / totalMacroGrams) * 100) : 0;
  const carbsPct = totalMacroGrams > 0 ? Math.round((calculatedCarbs / totalMacroGrams) * 100) : 0;
  const fatPct = totalMacroGrams > 0 ? Math.max(0, 100 - proteinPct - carbsPct) : 0;

  const handleServingSelect = (serving) => {
    setSelectedServingId(serving.serving_id);
    setGrams(Math.round(Number(serving.serving_size_g || 100)));
  };

  const handleGramChange = (e) => {
    const val = e.target.value;
    setGrams(val);
    setSelectedServingId(null);
  };

  const handleGramBlur = () => {
    const parsed = parseFloat(grams);
    if (!Number.isFinite(parsed)) {
      setGrams(100);
    } else if (parsed < 1) {
      setGrams(1);
    } else if (parsed > 5000) {
      setGrams(5000);
    } else {
      setGrams(parsed);
    }
  };

  const servings = food?.servings || [];

  return (
    <PageTransition>
      <div className="space-y-6 animate-fadeIn max-w-5xl mx-auto">
        {/* Back Link */}
        <div>
          <Link
            to="/foods"
            className="inline-flex items-center gap-2 text-sm text-slate-500 hover:text-emerald-600 transition-colors"
          >
            <ArrowLeft size={16} />
            <span>Quay lại Danh sách Thực phẩm</span>
          </Link>
        </div>

        {/* Loading Skeleton */}
        {isLoading && (
          <div className="space-y-6">
            <div className="p-8 bg-white border border-slate-200 rounded-3xl animate-pulse space-y-4">
              <div className="h-6 w-32 bg-slate-100 rounded-full"></div>
              <div className="h-10 w-72 bg-slate-100 rounded-xl"></div>
              <div className="h-4 w-96 bg-slate-100 rounded"></div>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              {[1, 2, 3, 4].map((i) => (
                <div key={i} className="p-6 bg-white border border-slate-200 rounded-3xl animate-pulse space-y-3">
                  <div className="h-4 w-20 bg-slate-100 rounded"></div>
                  <div className="h-8 w-28 bg-slate-100 rounded"></div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 404 Not Found State */}
        {!isLoading && isNotFound && (
          <div className="p-12 bg-white border border-slate-200 rounded-3xl text-center space-y-4">
            <div className="w-16 h-16 rounded-2xl bg-amber-500/10 text-amber-700 flex items-center justify-center mx-auto border border-amber-500/20">
              <AlertCircle size={32} />
            </div>
            <div className="space-y-1">
              <h1 className="text-xl font-bold text-slate-800">Món ăn không tồn tại hoặc đã bị gỡ bỏ</h1>
              <p className="text-sm text-slate-500 max-w-md mx-auto leading-relaxed">
                Không tìm thấy thông tin cho mã món ăn này. Món ăn có thể đã bị xóa hoặc đường dẫn không chính xác.
              </p>
            </div>
            <div className="pt-2">
              <Link
                to="/foods"
                className="inline-flex items-center gap-2 px-5 py-2.5 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl text-sm font-semibold transition-colors shadow-md shadow-emerald-500/20"
              >
                <ArrowLeft size={16} />
                <span>Xem danh sách món ăn khác</span>
              </Link>
            </div>
          </div>
        )}

        {/* Generic Error State */}
        {!isLoading && !isNotFound && error && (
          <div className="p-6 bg-red-500/10 border border-red-500/20 rounded-3xl text-center space-y-4">
            <div className="flex items-center justify-center gap-2 text-red-600 font-semibold text-sm">
              <AlertCircle size={20} />
              <span>{error}</span>
            </div>
            <div className="flex items-center justify-center gap-3">
              <button
                onClick={() => window.location.reload()}
                className="px-4 py-2 bg-red-500/20 hover:bg-red-500/30 text-red-600 rounded-xl text-xs font-semibold transition-colors flex items-center gap-1.5"
              >
                <RefreshCw size={14} />
                <span>Thử lại</span>
              </button>
              <Link
                to="/foods"
                className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 hover:text-slate-900 rounded-xl text-xs font-medium transition-colors"
              >
                Quay lại danh sách
              </Link>
            </div>
          </div>
        )}

        {/* Detail Content */}
        {!isLoading && !isNotFound && !error && food && (
          <div className="space-y-8">
            {/* Header Card */}
            <div className="p-6 sm:p-8 bg-white/90 border border-slate-200/90 rounded-3xl shadow-xl backdrop-blur-sm">
              <div className="flex flex-col sm:flex-row sm:items-start gap-5">
                {/* Large Food Icon Fallback */}
                <FoodThumb
                  name={food.name_vi}
                  category={food.category}
                  imageUrl={food.image_url}
                  className="h-20 w-20 sm:h-24 sm:w-24 rounded-3xl text-5xl shadow-sm"
                />

                <div className="space-y-3 flex-1">
                  <div>
                    <div className="flex items-center gap-2 flex-wrap mb-1">
                      <span className="px-3 py-1 rounded-full text-xs font-semibold bg-slate-100 text-emerald-600 border border-emerald-500/20">
                        {categoryDisplayNames[food.category] || food.category}
                      </span>
                      {food.is_verified && (
                        <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-600 border border-emerald-500/30">
                          <CheckCircle size={12} />
                          <span>Đã kiểm định</span>
                        </span>
                      )}
                      {food.cuisine_type && (
                        <span className="px-2.5 py-1 rounded-full text-xs font-medium bg-slate-100/80 text-slate-600 border border-slate-200/60">
                          Ẩm thực: {food.cuisine_type}
                        </span>
                      )}
                    </div>

                    <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {food.name_vi}
                    </h1>
                    {food.name_en && (
                      <p className="text-base text-slate-500 mt-0.5">
                        Tên tiếng Anh: <span className="text-slate-600">{food.name_en}</span>
                      </p>
                    )}
                  </div>

                  {food.description && (
                    <p className="text-sm text-slate-600 leading-relaxed max-w-3xl pt-1">
                      {food.description}
                    </p>
                  )}

                  {food.source && (
                    <div className="flex items-center gap-1.5 text-xs text-slate-500 pt-1">
                      <Info size={13} />
                      <span>Nguồn tham chiếu: {food.source}</span>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Baseline Nutrition Overview (per 100g) */}
            <section className="space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Flame size={18} className="text-emerald-600" />
                  <h2 className="text-base font-bold text-slate-800">
                    Thành phần dinh dưỡng tiêu chuẩn (trên 100g)
                  </h2>
                </div>
                <span className="text-xs text-slate-500 font-mono">100g</span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                {/* Calories Card */}
                <div className="p-5 bg-white border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Năng lượng</span>
                    <Flame size={16} className="text-amber-700" />
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {Math.round(baselineCalories).toLocaleString('vi-VN')}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">kcal</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">trên 100g sản phẩm</p>
                </div>

                {/* Protein Card */}
                <div className="p-5 bg-white border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Chất đạm (Protein)</span>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-blue-500/15 text-blue-700">
                      PRO
                    </span>
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {baselineProtein.toFixed(1)}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">g</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">trên 100g sản phẩm</p>
                </div>

                {/* Carbs Card */}
                <div className="p-5 bg-white border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Tinh bột (Carbs)</span>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-amber-500/15 text-amber-700">
                      CHO
                    </span>
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {baselineCarbs.toFixed(1)}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">g</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">trên 100g sản phẩm</p>
                </div>

                {/* Fat Card */}
                <div className="p-5 bg-white border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Chất béo (Fat)</span>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-pink-500/15 text-pink-700">
                      FAT
                    </span>
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {baselineFat.toFixed(1)}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">g</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">trên 100g sản phẩm</p>
                </div>
              </div>
            </section>

            {/* Serving & Gram Nutrition Calculator */}
            <section className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl space-y-6 shadow-xl">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 pb-4 border-b border-slate-200">
                <div className="flex items-center gap-2.5">
                  <div className="p-2 rounded-xl bg-emerald-500/10 text-emerald-600">
                    <Calculator size={20} />
                  </div>
                  <div>
                    <h2 className="text-lg font-bold text-slate-800">Công cụ tính toán dinh dưỡng</h2>
                    <p className="text-xs text-slate-500">
                      Chọn khẩu phần định sẵn hoặc tùy chỉnh số gram để tính calo thực tế
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-1.5 text-xs text-emerald-600 font-medium">
                  <Scale size={14} />
                  <span>Quy đổi tức thì</span>
                </div>
              </div>

              {/* Servings Preset Selection (if available) */}
              {servings.length > 0 && (
                <div className="space-y-2.5">
                  <span className="text-xs font-semibold text-slate-600 block">
                    Khẩu phần định lượng có sẵn:
                  </span>
                  <div className="flex items-center gap-2 flex-wrap">
                    {servings.map((serving) => {
                      const isSelected = selectedServingId === serving.serving_id;
                      const servingGrams = Math.round(Number(serving.serving_size_g || 100));

                      return (
                        <button
                          key={serving.serving_id}
                          type="button"
                          onClick={() => handleServingSelect(serving)}
                          className={`px-4 py-2 rounded-2xl text-xs font-medium transition-all flex items-center gap-2 border ${
                            isSelected
                              ? 'bg-emerald-500/15 text-emerald-600 border-emerald-500/40 shadow-sm'
                              : 'bg-slate-50 text-slate-600 hover:text-slate-900 hover:bg-slate-100/60 border-slate-200'
                          }`}
                        >
                          <Tag size={13} className={isSelected ? 'text-emerald-600' : 'text-slate-500'} />
                          <span>{serving.description || `${servingGrams}g`}</span>
                          <span className="text-[11px] text-slate-500 font-mono">({servingGrams}g)</span>
                          {serving.is_default && (
                            <span className="text-[10px] px-1.5 py-0.2 bg-emerald-500/20 text-emerald-600 rounded">
                              Mặc định
                            </span>
                          )}
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Gram Input Field & Quick Buttons */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 items-end">
                <div className="space-y-2">
                  <label htmlFor="gram-input" className="text-xs font-semibold text-slate-600 block">
                    Khối lượng ăn thực tế (gram):
                  </label>
                  <div className="relative">
                    <input
                      id="gram-input"
                      type="number"
                      min="1"
                      max="5000"
                      value={grams}
                      onChange={handleGramChange}
                      onBlur={handleGramBlur}
                      placeholder="100"
                      className="w-full pl-4 pr-14 py-3 bg-slate-50 border border-slate-200 rounded-2xl text-base font-bold text-slate-800 focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition-colors"
                    />
                    <span className="absolute right-4 top-1/2 -translate-y-1/2 text-xs font-bold text-slate-500">
                      gram
                    </span>
                  </div>
                </div>

                {/* Quick gram buttons */}
                <div className="space-y-2">
                  <span className="text-xs text-slate-500 block">Chọn nhanh khối lượng:</span>
                  <div className="flex items-center gap-2 flex-wrap">
                    {[50, 100, 150, 200, 300].map((quickGram) => (
                      <button
                        key={quickGram}
                        type="button"
                        onClick={() => {
                          setGrams(quickGram);
                          setSelectedServingId(null);
                        }}
                        className={`px-3 py-2 rounded-xl text-xs font-medium border transition-colors ${
                          Number(grams) === quickGram && !selectedServingId
                            ? 'bg-emerald-500/20 text-emerald-600 border-emerald-500/40'
                            : 'bg-slate-50 text-slate-500 hover:text-slate-900 border-slate-200'
                        }`}
                      >
                        {quickGram}g
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Calculated Result Display Card */}
              <div className="p-6 bg-slate-50 border border-slate-200/90 rounded-2xl space-y-4">
                <div className="flex items-center justify-between text-xs pb-3 border-b border-slate-200">
                  <span className="text-slate-500">
                    Kết quả định lượng cho <strong className="text-emerald-600">{currentGrams}g</strong> món ăn:
                  </span>
                  <span className="text-[11px] text-slate-500">Tỷ lệ: ×{ratio.toFixed(2)}</span>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  {/* Calculated Calories */}
                  <div className="p-4 bg-white rounded-xl border border-slate-200">
                    <span className="text-xs text-slate-500 block mb-1">Năng lượng nạp vào</span>
                    <div className="flex items-baseline gap-1 text-amber-700 font-bold text-2xl">
                      <Flame size={18} />
                      <span>{calculatedCalories.toLocaleString('vi-VN')}</span>
                      <span className="text-xs font-normal text-slate-500">kcal</span>
                    </div>
                  </div>

                  {/* Calculated Protein */}
                  <div className="p-4 bg-white rounded-xl border border-slate-200">
                    <span className="text-xs text-slate-500 block mb-1">Chất đạm (Protein)</span>
                    <div className="text-2xl font-bold text-emerald-600">
                      {calculatedProtein} <span className="text-xs font-normal text-slate-500">g</span>
                    </div>
                  </div>

                  {/* Calculated Carbs */}
                  <div className="p-4 bg-white rounded-xl border border-slate-200">
                    <span className="text-xs text-slate-500 block mb-1">Tinh bột (Carbs)</span>
                    <div className="text-2xl font-bold text-blue-600">
                      {calculatedCarbs} <span className="text-xs font-normal text-slate-500">g</span>
                    </div>
                  </div>

                  {/* Calculated Fat */}
                  <div className="p-4 bg-white rounded-xl border border-slate-200">
                    <span className="text-xs text-slate-500 block mb-1">Chất béo (Fat)</span>
                    <div className="text-2xl font-bold text-purple-600">
                      {calculatedFat} <span className="text-xs font-normal text-slate-500">g</span>
                    </div>
                  </div>
                </div>

                {/* Macro Distribution Bar */}
                {totalMacroGrams > 0 && (
                  <div className="space-y-2 pt-2">
                    <div className="flex items-center justify-between text-xs text-slate-500">
                      <span>Tỷ lệ phân bổ đa lượng (Macro Balance):</span>
                      <span className="font-medium text-slate-600">
                        P: {proteinPct}% • C: {carbsPct}% • F: {fatPct}%
                      </span>
                    </div>
                    <div className="w-full h-2 rounded-full overflow-hidden bg-slate-100 flex">
                      <div
                        className="bg-blue-500 h-full transition-all duration-300"
                        style={{ width: `${proteinPct}%` }}
                        title={`Protein: ${proteinPct}%`}
                      ></div>
                      <div
                        className="bg-amber-400 h-full transition-all duration-300"
                        style={{ width: `${carbsPct}%` }}
                        title={`Carbs: ${carbsPct}%`}
                      ></div>
                      <div
                        className="bg-pink-500 h-full transition-all duration-300"
                        style={{ width: `${fatPct}%` }}
                        title={`Fat: ${fatPct}%`}
                      ></div>
                    </div>
                  </div>
                )}
              </div>
            </section>
          </div>
        )}
      </div>
    </PageTransition>
  );
};

export default FoodDetailPage;
