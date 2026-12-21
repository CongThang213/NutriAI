import React, { useState, useEffect } from 'react';
import { Search, X, ChefHat, Apple, Flame, Clock, StickyNote, ArrowLeft, Check, Sparkles, AlertCircle } from 'lucide-react';
import { searchNutritionApi, calculateNutritionApi } from '../../api/nutritionApi';
import { createFoodLogApi } from '../../api/foodLogApi';
import { getApiErrorMessage } from '../../api/httpClient';
import { toApiDate, getCurrentTimeString } from '../../utils/dateUtils';

const QUANTITY_PRESETS = [0.5, 1, 1.5, 2];

const mealOptions = [
  { value: 'breakfast', label: 'Bữa sáng' },
  { value: 'lunch', label: 'Bữa trưa' },
  { value: 'dinner', label: 'Bữa tối' },
  { value: 'snack', label: 'Bữa phụ' },
];

const AddFoodLogModal = ({ isOpen, onClose, initialMealType = 'breakfast', selectedDate, onSuccess }) => {
  // Step 1 vs Step 2
  const [selectedCandidate, setSelectedCandidate] = useState(null);

  // Search state
  const [query, setQuery] = useState('');
  const [itemTypeFilter, setItemTypeFilter] = useState('all'); // 'all' | 'recipe' | 'food'
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [searchError, setSearchError] = useState('');
  const [hasSearched, setHasSearched] = useState(false);

  // Configuration state
  const [portionGrams, setPortionGrams] = useState(100);
  const [quantity, setQuantity] = useState(1.0);
  const [mealType, setMealType] = useState(initialMealType);
  const [mealTime, setMealTime] = useState(getCurrentTimeString().slice(0, 5));
  const [notes, setNotes] = useState('');

  // Nutrition Preview State
  const [previewNutrition, setPreviewNutrition] = useState(null);
  const [isLoadingPreview, setIsLoadingPreview] = useState(false);
  const [previewError, setPreviewError] = useState('');

  // Form submission state
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState('');

  // Update initialMealType when opening
  useEffect(() => {
    if (isOpen) {
      setMealType(initialMealType || 'breakfast');
      setMealTime(getCurrentTimeString().slice(0, 5));
    }
  }, [isOpen, initialMealType]);

  // Debounced search effect
  useEffect(() => {
    if (!isOpen || selectedCandidate) return;

    const trimmedQuery = query.trim();
    if (!trimmedQuery) {
      setSearchResults([]);
      setHasSearched(false);
      setSearchError('');
      return;
    }

    let isCurrent = true;
    const timer = setTimeout(async () => {
      setIsSearching(true);
      setSearchError('');

      try {
        const itemTypes = itemTypeFilter === 'all'
          ? ['food', 'recipe']
          : [itemTypeFilter];

        const data = await searchNutritionApi({
          query: trimmedQuery,
          limit: 12,
          threshold: 45,
          item_types: itemTypes,
          return_top_k: true,
        });

        if (!isCurrent) return;
        setSearchResults(Array.isArray(data?.candidates) ? data.candidates : []);
        setHasSearched(true);
      } catch (err) {
        if (!isCurrent) return;
        setSearchError(getApiErrorMessage(err, 'Không thể tìm kiếm thực phẩm. Vui lòng thử lại.'));
      } finally {
        if (isCurrent) {
          setIsSearching(false);
        }
      }
    }, 300);

    return () => {
      isCurrent = false;
      clearTimeout(timer);
    };
  }, [isOpen, query, itemTypeFilter, selectedCandidate]);

  // Debounced nutrition calculation preview when portionGrams or quantity changes
  useEffect(() => {
    if (!selectedCandidate) return;

    const gramsNum = parseFloat(portionGrams);
    if (isNaN(gramsNum) || gramsNum <= 0) {
      setPreviewNutrition(null);
      return;
    }

    let isCurrent = true;
    const timer = setTimeout(async () => {
      setIsLoadingPreview(true);
      setPreviewError('');

      try {
        const data = await calculateNutritionApi({
          item_id: selectedCandidate.item_id || selectedCandidate.item?.recipe_id || selectedCandidate.item?.food_id,
          item_type: selectedCandidate.item_type,
          portion_grams: gramsNum * (parseFloat(quantity) || 1),
        });

        if (!isCurrent) return;
        setPreviewNutrition(data?.nutrition || null);
      } catch (err) {
        if (!isCurrent) return;
        setPreviewError(getApiErrorMessage(err, 'Không thể tính toán khẩu phần.'));
      } finally {
        if (isCurrent) {
          setIsLoadingPreview(false);
        }
      }
    }, 250);

    return () => {
      isCurrent = false;
      clearTimeout(timer);
    };
  }, [selectedCandidate, portionGrams, quantity]);

  // When candidate is selected
  const handleSelectCandidate = (candidate) => {
    setSelectedCandidate(candidate);
    setSubmitError('');

    // Determine default grams
    let defaultGrams = 100;
    if (candidate.item_type === 'recipe') {
      defaultGrams = candidate.item?.default_portion_grams || 400;
    }
    setPortionGrams(defaultGrams);
    setQuantity(1.0);
  };

  const handleResetToSearch = () => {
    setSelectedCandidate(null);
    setPreviewNutrition(null);
    setSubmitError('');
  };

  const handleClose = () => {
    setSelectedCandidate(null);
    setQuery('');
    setSearchResults([]);
    setHasSearched(false);
    setPortionGrams(100);
    setQuantity(1.0);
    setNotes('');
    setSubmitError('');
    onClose();
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedCandidate || isSubmitting) return;

    const gramsNum = parseFloat(portionGrams);
    const qtyNum = parseFloat(quantity);

    if (isNaN(gramsNum) || gramsNum <= 0) {
      setSubmitError('Khối lượng khẩu phần phải lớn hơn 0g.');
      return;
    }
    if (isNaN(qtyNum) || qtyNum <= 0) {
      setSubmitError('Số lượng phải lớn hơn 0.');
      return;
    }

    setIsSubmitting(true);
    setSubmitError('');

    try {
      const payload = {
        item_id: selectedCandidate.item_id || selectedCandidate.item?.recipe_id || selectedCandidate.item?.food_id,
        item_type: selectedCandidate.item_type,
        meal_type: mealType,
        meal_date: toApiDate(selectedDate),
        quantity: qtyNum,
        portion_grams: gramsNum,
        meal_time: mealTime ? `${mealTime}:00` : null,
        notes: notes.trim() || null,
      };

      await createFoodLogApi(payload);
      handleClose();
      onSuccess?.();
    } catch (err) {
      setSubmitError(getApiErrorMessage(err, 'Không thể lưu nhật ký món ăn. Vui lòng thử lại.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 !mt-0">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/70 backdrop-blur-sm transition-opacity"
        onClick={handleClose}
      />

      {/* Modal Dialog */}
      <div className="relative bg-white border border-slate-200 rounded-3xl w-full max-w-xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden animate-fadeIn">
        {/* Modal Header */}
        <div className="flex items-center justify-between p-5 border-b border-slate-200">
          <div className="flex items-center gap-2.5">
            {selectedCandidate && (
              <button
                type="button"
                onClick={handleResetToSearch}
                className="p-1.5 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors mr-1"
                title="Quay lại tìm kiếm"
              >
                <ArrowLeft size={18} />
              </button>
            )}
            <div>
              <h2 className="text-lg font-bold text-slate-800 tracking-tight">
                {selectedCandidate ? 'Cấu hình khẩu phần' : 'Thêm món ăn vào nhật ký'}
              </h2>
              <p className="text-xs text-slate-500">
                {selectedCandidate
                  ? selectedCandidate.item_name
                  : `Chọn món cho ${mealOptions.find((m) => m.value === mealType)?.label || 'bữa ăn'}`}
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={handleClose}
            className="p-2 rounded-xl text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors"
          >
            <X size={18} />
          </button>
        </div>

        {/* Modal Body */}
        <div className="flex-1 overflow-y-auto p-5 space-y-5">
          {submitError && (
            <div className="p-3 bg-red-500/10 border border-red-500/30 rounded-xl text-xs text-red-600 flex items-start gap-2">
              <AlertCircle size={16} className="text-red-600 flex-shrink-0 mt-0.5" />
              <span>{submitError}</span>
            </div>
          )}

          {/* ======================================================== */}
          {/* STEP 1: SEARCH & SELECT VIEW */}
          {/* ======================================================== */}
          {!selectedCandidate ? (
            <div className="space-y-4">
              {/* Search Bar */}
              <div className="relative">
                <Search size={17} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
                <input
                  type="text"
                  placeholder="Tìm món ăn, phở, bún, cơm, hoa quả..."
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  autoFocus
                  className="w-full bg-cream border border-slate-200 focus:border-emerald-500 rounded-xl pl-10 pr-4 py-2.5 text-sm text-slate-800 placeholder-slate-400 focus:outline-none transition-colors"
                />
              </div>

              {/* Scope Filter Chips */}
              <div className="flex items-center gap-2">
                {[
                  { id: 'all', label: 'Tất cả' },
                  { id: 'recipe', label: 'Công thức & Món' },
                  { id: 'food', label: 'Nguyên liệu' },
                ].map((chip) => (
                  <button
                    key={chip.id}
                    type="button"
                    onClick={() => setItemTypeFilter(chip.id)}
                    className={`px-3 py-1 rounded-xl text-xs font-semibold transition-all ${
                      itemTypeFilter === chip.id
                        ? 'bg-emerald-500/15 text-emerald-600 border border-emerald-500/30'
                        : 'bg-cream text-slate-500 border border-slate-200 hover:text-slate-900'
                    }`}
                  >
                    {chip.label}
                  </button>
                ))}
              </div>

              {/* Candidates List */}
              <div className="space-y-2 pt-1">
                {isSearching && (
                  <div className="py-8 text-center text-xs text-slate-500 flex items-center justify-center gap-2">
                    <Sparkles size={16} className="text-emerald-600 animate-spin" />
                    <span>Đang tìm kiếm món ăn...</span>
                  </div>
                )}

                {searchError && (
                  <div className="p-3 bg-red-500/10 border border-red-500/30 rounded-xl text-xs text-red-600">
                    {searchError}
                  </div>
                )}

                {!isSearching && hasSearched && searchResults.length === 0 && (
                  <div className="py-8 text-center text-xs text-slate-500 rounded-2xl border border-dashed border-slate-200 bg-cream/50 p-4">
                    Không tìm thấy món ăn nào phù hợp với &ldquo;{query}&rdquo;. Vui lòng thử từ khóa khác.
                  </div>
                )}

                {!isSearching && !hasSearched && !query && (
                  <div className="py-8 text-center text-xs text-slate-500">
                    Nhập tên món ăn hoặc nguyên liệu để tra cứu dinh dưỡng chuẩn xác.
                  </div>
                )}

                {searchResults.map((cand) => {
                  const isRecipe = cand.item_type === 'recipe';
                  const Icon = isRecipe ? ChefHat : Apple;
                  const cals = isRecipe
                    ? cand.item?.nutrition?.calories_per_serving
                    : cand.item?.nutrition?.calories_per_100g;

                  return (
                    <button
                      key={`${cand.item_type}-${cand.item_id}`}
                      type="button"
                      onClick={() => handleSelectCandidate(cand)}
                      className="w-full p-3 rounded-2xl bg-cream border border-slate-200/80 hover:border-emerald-500/40 hover:bg-slate-50 text-left transition-all flex items-center justify-between gap-3 group active:scale-[0.99]"
                    >
                      <div className="flex items-center gap-3 min-w-0">
                        <div
                          className={`w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0 ${
                            isRecipe
                              ? 'bg-amber-500/10 text-amber-700 border border-amber-500/20'
                              : 'bg-emerald-500/10 text-emerald-600 border border-emerald-500/20'
                          }`}
                        >
                          <Icon size={18} />
                        </div>
                        <div className="min-w-0">
                          <p className="font-semibold text-sm text-slate-800 truncate group-hover:text-emerald-600 transition-colors">
                            {cand.item_name}
                          </p>
                          <p className="text-[11px] text-slate-500">
                            {isRecipe
                              ? `Công thức • ${cand.item?.default_portion_grams || 400}g / khẩu phần`
                              : `Nguyên liệu • 100g cơ bản`}
                          </p>
                        </div>
                      </div>

                      {cals !== undefined && cals !== null && (
                        <div className="text-right flex-shrink-0">
                          <span className="font-bold text-sm text-slate-800">{Number(cals).toFixed(0)}</span>
                          <span className="text-[11px] text-slate-500 ml-1">kcal</span>
                        </div>
                      )}
                    </button>
                  );
                })}
              </div>
            </div>
          ) : (
            /* ======================================================== */
            /* STEP 2: CONFIGURE PORTION & MEAL FORM */
            /* ======================================================== */
            <form id="add-food-form" onSubmit={handleSubmit} className="space-y-4">
              {/* Selected Candidate Banner */}
              <div className="p-3.5 rounded-2xl bg-cream border border-slate-200 flex items-center justify-between gap-3">
                <div className="flex items-center gap-3 min-w-0">
                  <div
                    className={`w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0 ${
                      selectedCandidate.item_type === 'recipe'
                        ? 'bg-amber-500/10 text-amber-700 border border-amber-500/20'
                        : 'bg-emerald-500/10 text-emerald-600 border border-emerald-500/20'
                    }`}
                  >
                    {selectedCandidate.item_type === 'recipe' ? <ChefHat size={18} /> : <Apple size={18} />}
                  </div>
                  <div className="min-w-0">
                    <h3 className="font-bold text-sm text-slate-800 truncate">{selectedCandidate.item_name}</h3>
                    <p className="text-[11px] text-slate-500">
                      {selectedCandidate.item_type === 'recipe' ? 'Công thức chế biến' : 'Nguyên liệu thực phẩm'}
                    </p>
                  </div>
                </div>

                <button
                  type="button"
                  onClick={handleResetToSearch}
                  className="text-xs text-emerald-600 hover:underline flex-shrink-0"
                >
                  Đổi món
                </button>
              </div>

              {/* Portion Input & Multiplier */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1">
                    Khối lượng khẩu phần (gam)
                  </label>
                  <input
                    type="number"
                    min="1"
                    max="5000"
                    step="1"
                    value={portionGrams}
                    onChange={(e) => setPortionGrams(e.target.value)}
                    required
                    className="w-full bg-cream border border-slate-200 focus:border-emerald-500 rounded-xl px-3.5 py-2 text-sm text-slate-800 focus:outline-none transition-colors"
                  />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1">
                    Hệ số số lượng (Quantity)
                  </label>
                  <div className="flex items-center gap-1.5">
                    {QUANTITY_PRESETS.map((q) => (
                      <button
                        key={q}
                        type="button"
                        onClick={() => setQuantity(q)}
                        className={`flex-1 py-2 text-xs font-bold rounded-xl transition-all ${
                          quantity === q
                            ? 'bg-emerald-500 text-white shadow-sm'
                            : 'bg-cream text-slate-500 border border-slate-200 hover:text-slate-900'
                        }`}
                      >
                        {q}x
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Live Nutrition Preview Box */}
              <div className="p-4 rounded-2xl bg-cream border border-slate-200 space-y-2">
                <div className="flex items-center justify-between text-xs text-slate-500">
                  <span className="font-semibold text-slate-800 flex items-center gap-1">
                    <Sparkles size={13} className="text-emerald-600" />
                    <span>Dinh dưỡng ước tính (từ máy chủ)</span>
                  </span>
                  {isLoadingPreview && (
                    <span className="text-[11px] text-emerald-600">Đang tính toán...</span>
                  )}
                </div>

                {previewError && (
                  <p className="text-xs text-amber-700">{previewError}</p>
                )}

                {previewNutrition && (
                  <div className="grid grid-cols-4 gap-2 text-center pt-1">
                    <div className="p-2 rounded-xl bg-slate-50/60 border border-slate-200/80">
                      <p className="text-[10px] text-slate-500 font-medium">Năng lượng</p>
                      <p className="text-base font-extrabold text-slate-800">
                        {Number(previewNutrition.calories || 0).toFixed(0)}
                      </p>
                      <span className="text-[9px] text-slate-500">kcal</span>
                    </div>
                    <div className="p-2 rounded-xl bg-slate-50/60 border border-slate-200/80">
                      <p className="text-[10px] text-emerald-600 font-medium">Đạm</p>
                      <p className="text-sm font-bold text-slate-800">
                        {Number(previewNutrition.protein_g || 0).toFixed(1)}
                      </p>
                      <span className="text-[9px] text-slate-500">g</span>
                    </div>
                    <div className="p-2 rounded-xl bg-slate-50/60 border border-slate-200/80">
                      <p className="text-[10px] text-blue-600 font-medium">Carbs</p>
                      <p className="text-sm font-bold text-slate-800">
                        {Number(previewNutrition.carbs_g || 0).toFixed(1)}
                      </p>
                      <span className="text-[9px] text-slate-500">g</span>
                    </div>
                    <div className="p-2 rounded-xl bg-slate-50/60 border border-slate-200/80">
                      <p className="text-[10px] text-purple-600 font-medium">Chất béo</p>
                      <p className="text-sm font-bold text-slate-800">
                        {Number(previewNutrition.fat_g || 0).toFixed(1)}
                      </p>
                      <span className="text-[9px] text-slate-500">g</span>
                    </div>
                  </div>
                )}
              </div>

              {/* Meal Type & Time */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1">
                    Bữa ăn
                  </label>
                  <select
                    value={mealType}
                    onChange={(e) => setMealType(e.target.value)}
                    className="w-full bg-cream border border-slate-200 focus:border-emerald-500 rounded-xl px-3.5 py-2 text-sm text-slate-800 focus:outline-none transition-colors"
                  >
                    {mealOptions.map((opt) => (
                      <option key={opt.value} value={opt.value}>
                        {opt.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1">
                    Thời gian ăn (HH:MM)
                  </label>
                  <input
                    type="time"
                    value={mealTime}
                    onChange={(e) => setMealTime(e.target.value)}
                    className="w-full bg-cream border border-slate-200 focus:border-emerald-500 rounded-xl px-3.5 py-2 text-sm text-slate-800 focus:outline-none transition-colors"
                  />
                </div>
              </div>

              {/* Notes */}
              <div>
                <label className="block text-xs font-semibold text-slate-600 mb-1">
                  Ghi chú bữa ăn (tùy chọn)
                </label>
                <textarea
                  rows="2"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Ví dụ: Ăn ngoài hàng, ít đường, nhiều rau..."
                  className="w-full bg-cream border border-slate-200 focus:border-emerald-500 rounded-xl p-3 text-xs text-slate-800 placeholder-slate-400 focus:outline-none transition-colors resize-none"
                />
              </div>
            </form>
          )}
        </div>

        {/* Modal Footer */}
        {selectedCandidate && (
          <div className="p-4 border-t border-slate-200 bg-slate-50 flex items-center justify-end gap-3">
            <button
              type="button"
              onClick={handleClose}
              disabled={isSubmitting}
              className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors"
            >
              Hủy bỏ
            </button>
            <button
              type="submit"
              form="add-food-form"
              disabled={isSubmitting}
              className="flex items-center gap-2 px-5 py-2 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-50 text-white text-xs font-bold rounded-xl transition-all shadow-md shadow-emerald-500/20 active:scale-95"
            >
              {isSubmitting ? (
                <span>Đang lưu...</span>
              ) : (
                <>
                  <Check size={14} />
                  <span>Lưu nhật ký</span>
                </>
              )}
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default AddFoodLogModal;
