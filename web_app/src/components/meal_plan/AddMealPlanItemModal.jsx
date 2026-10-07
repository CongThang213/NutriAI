import React, { useEffect, useState, useMemo } from 'react';
import { X, Search, Utensils, BookOpen, Plus, Loader2 } from 'lucide-react';
import { searchFoodsApi, listFoodsApi } from '../../api/foodApi';
import { searchRecipesApi, listRecipesApi } from '../../api/recipeApi';
import { addMealPlanItemApi } from '../../api/mealPlanApi';
import { getApiErrorMessage } from '../../api/httpClient';

const MEAL_TYPES = [
  { id: 'breakfast', label: 'Bữa sáng' },
  { id: 'lunch', label: 'Bữa trưa' },
  { id: 'dinner', label: 'Bữa tối' },
  { id: 'snack', label: 'Bữa phụ' },
];

const AddMealPlanItemModal = ({
  isOpen,
  onClose,
  planId,
  planStartDate,
  planEndDate,
  defaultDate,
  defaultMealType = 'breakfast',
  onSuccess,
}) => {
  const [tab, setTab] = useState('food'); // 'food' or 'recipe'
  const [selectedMealType, setSelectedMealType] = useState(defaultMealType);
  const [dayDate, setDayDate] = useState(defaultDate || planStartDate || '');

  // Search state
  const [searchTerm, setSearchTerm] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [isLoadingSearch, setIsLoadingSearch] = useState(false);
  const [selectedItem, setSelectedItem] = useState(null);

  // Portion state
  const [servingSizeG, setServingSizeG] = useState(100);
  const [quantity, setQuantity] = useState(1);
  const [notes, setNotes] = useState('');

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (defaultDate) setDayDate(defaultDate);
    if (defaultMealType) setSelectedMealType(defaultMealType);
  }, [defaultDate, defaultMealType]);

  // Load initial / search items
  useEffect(() => {
    if (!isOpen) return;

    let isCurrent = true;
    const timer = setTimeout(async () => {
      setIsLoadingSearch(true);
      setError('');

      try {
        if (tab === 'food') {
          const res = searchTerm.trim()
            ? await searchFoodsApi(searchTerm.trim(), { limit: 20 })
            : await listFoodsApi({ limit: 20 });
          if (isCurrent) setSearchResults(Array.isArray(res?.foods) ? res.foods : []);
        } else {
          const res = searchTerm.trim()
            ? await searchRecipesApi(searchTerm.trim(), { limit: 20 })
            : await listRecipesApi({ limit: 20 });
          if (isCurrent) setSearchResults(Array.isArray(res) ? res : []);
        }
      } catch {
        if (isCurrent) setError('Không thể tải danh sách món ăn/công thức.');
      } finally {
        if (isCurrent) setIsLoadingSearch(false);
      }
    }, 250);

    return () => {
      isCurrent = false;
      clearTimeout(timer);
    };
  }, [isOpen, tab, searchTerm]);

  // Estimated nutrition preview
  const estimatedNutrition = useMemo(() => {
    if (!selectedItem) return null;
    const q = Number(quantity) || 1;

    if (tab === 'food') {
      const s = Number(servingSizeG) || 100;
      const ratio = (s * q) / 100;
      return {
        calories: Math.round(Number(selectedItem.calories_per_100g || 0) * ratio),
        protein: (Number(selectedItem.protein_per_100g || 0) * ratio).toFixed(1),
        carbs: (Number(selectedItem.carbs_per_100g || 0) * ratio).toFixed(1),
        fat: (Number(selectedItem.fat_per_100g || 0) * ratio).toFixed(1),
      };
    } else {
      return {
        calories: Math.round(Number(selectedItem.calories_per_serving || 0) * q),
        protein: (Number(selectedItem.protein_per_serving || 0) * q).toFixed(1),
        carbs: (Number(selectedItem.carbs_per_serving || 0) * q).toFixed(1),
        fat: (Number(selectedItem.fat_per_serving || 0) * q).toFixed(1),
      };
    }
  }, [selectedItem, tab, servingSizeG, quantity]);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!selectedItem) {
      setError('Vui lòng chọn một món ăn hoặc công thức.');
      return;
    }

    setIsSubmitting(true);
    setError('');

    try {
      const payload = {
        day_date: dayDate,
        meal_type: selectedMealType,
        quantity: Number(quantity) || 1,
        notes: notes.trim() || undefined,
      };

      if (tab === 'food') {
        payload.food_id = selectedItem.food_id;
        payload.serving_size_g = Number(servingSizeG) || 100;
        payload.unit = 'g';
      } else {
        payload.recipe_id = selectedItem.recipe_id;
        payload.unit = 'phần';
      }

      const item = await addMealPlanItemApi(planId, payload);
      onSuccess(item);
      onClose();
    } catch (err) {
      setError(getApiErrorMessage(err, 'Không thể thêm món ăn vào kế hoạch.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
      <div className="bg-white dark:bg-slate-900 rounded-2xl w-full max-w-2xl shadow-2xl overflow-hidden border border-slate-200 dark:border-slate-800 flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="flex items-center justify-between p-5 border-b border-slate-100 dark:border-slate-800 shrink-0">
          <div className="flex items-center gap-2">
            <div className="p-2 bg-emerald-100 dark:bg-emerald-950/60 rounded-xl text-emerald-600 dark:text-emerald-400">
              <Plus className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold text-slate-900 dark:text-white">
              Thêm món vào kế hoạch
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Tab selector */}
        <div className="flex border-b border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/50 p-1.5 gap-1.5 shrink-0">
          <button
            type="button"
            onClick={() => {
              setTab('food');
              setSelectedItem(null);
            }}
            className={`flex-1 py-2 px-3 rounded-lg text-sm font-semibold transition flex items-center justify-center gap-2 ${
              tab === 'food'
                ? 'bg-white dark:bg-slate-800 text-emerald-600 dark:text-emerald-400 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <Utensils className="w-4 h-4" />
            Món ăn đơn lẻ (Food)
          </button>
          <button
            type="button"
            onClick={() => {
              setTab('recipe');
              setSelectedItem(null);
            }}
            className={`flex-1 py-2 px-3 rounded-lg text-sm font-semibold transition flex items-center justify-center gap-2 ${
              tab === 'recipe'
                ? 'bg-white dark:bg-slate-800 text-emerald-600 dark:text-emerald-400 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <BookOpen className="w-4 h-4" />
            Công thức món (Recipe)
          </button>
        </div>

        {error && (
          <div className="mx-5 mt-4 p-3 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-900 text-rose-600 dark:text-rose-400 text-sm shrink-0">
            {error}
          </div>
        )}

        {/* Form Body */}
        <form onSubmit={handleSubmit} className="flex-1 overflow-y-auto p-5 space-y-4">
          {/* Target Day & Meal Type */}
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Ngày ăn *
              </label>
              <input
                type="date"
                required
                min={planStartDate}
                max={planEndDate}
                value={dayDate}
                onChange={(e) => setDayDate(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-sm outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Bữa ăn *
              </label>
              <select
                value={selectedMealType}
                onChange={(e) => setSelectedMealType(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-sm outline-none focus:ring-2 focus:ring-emerald-500"
              >
                {MEAL_TYPES.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Search box */}
          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Tìm kiếm {tab === 'food' ? 'món ăn' : 'công thức'} *
            </label>
            <div className="relative">
              <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder={tab === 'food' ? 'VD: Ức gà, Trứng gà, Cơm trắng...' : 'VD: Phở bò, Canh chua cá, Bún chả...'}
                className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-sm outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
          </div>

          {/* Search Results List */}
          <div className="border border-slate-200 dark:border-slate-800 rounded-xl overflow-hidden max-h-48 overflow-y-auto divide-y divide-slate-100 dark:divide-slate-800/60">
            {isLoadingSearch ? (
              <div className="p-4 flex items-center justify-center gap-2 text-slate-500 text-sm">
                <Loader2 className="w-4 h-4 animate-spin text-emerald-500" />
                Đang tìm kiếm...
              </div>
            ) : searchResults.length === 0 ? (
              <div className="p-4 text-center text-slate-400 text-sm">
                Không tìm thấy kết quả phù hợp.
              </div>
            ) : (
              searchResults.map((item) => {
                const id = tab === 'food' ? item.food_id : item.recipe_id;
                const isSelected = (tab === 'food' ? selectedItem?.food_id : selectedItem?.recipe_id) === id;
                const title = item.name_vi || item.name_en;
                const cal = tab === 'food' ? `${Math.round(item.calories_per_100g || 0)} kcal / 100g` : `${Math.round(item.calories_per_serving || 0)} kcal / phần`;

                return (
                  <button
                    key={id}
                    type="button"
                    onClick={() => setSelectedItem(item)}
                    className={`w-full text-left p-3 flex items-center justify-between text-sm transition ${
                      isSelected
                        ? 'bg-emerald-50 dark:bg-emerald-950/40 text-emerald-800 dark:text-emerald-300 font-semibold'
                        : 'hover:bg-slate-50 dark:hover:bg-slate-800/50 text-slate-800 dark:text-slate-200'
                    }`}
                  >
                    <div>
                      <div className="font-medium">{title}</div>
                      <div className="text-xs text-slate-500 dark:text-slate-400">{item.category || 'Món ăn'}</div>
                    </div>
                    <div className="text-xs font-semibold text-emerald-600 dark:text-emerald-400">
                      {cal}
                    </div>
                  </button>
                );
              })
            )}
          </div>

          {/* Quantity & Serving Size */}
          {selectedItem && (
            <div className="p-4 bg-emerald-50/60 dark:bg-emerald-950/20 rounded-xl border border-emerald-100 dark:border-emerald-900/40 space-y-3">
              <div className="font-semibold text-emerald-900 dark:text-emerald-300 text-sm">
                Đã chọn: {selectedItem.name_vi || selectedItem.name_en}
              </div>

              <div className="grid grid-cols-2 gap-3">
                {tab === 'food' && (
                  <div>
                    <label className="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">
                      Khối lượng khẩu phần (gam)
                    </label>
                    <input
                      type="number"
                      min="1"
                      value={servingSizeG}
                      onChange={(e) => setServingSizeG(e.target.value)}
                      className="w-full px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-sm outline-none"
                    />
                  </div>
                )}
                <div className={tab === 'recipe' ? 'col-span-2' : ''}>
                  <label className="block text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">
                    Số lượng {tab === 'recipe' ? '(phần)' : '(lần)'}
                  </label>
                  <input
                    type="number"
                    step="0.5"
                    min="0.5"
                    value={quantity}
                    onChange={(e) => setQuantity(e.target.value)}
                    className="w-full px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-sm outline-none"
                  />
                </div>
              </div>

              {/* Nutrition estimation badge */}
              {estimatedNutrition && (
                <div className="flex flex-wrap gap-2 text-xs pt-1">
                  <span className="px-2.5 py-1 rounded-md bg-emerald-100 dark:bg-emerald-900/60 text-emerald-800 dark:text-emerald-200 font-bold">
                    {estimatedNutrition.calories} kcal
                  </span>
                  <span className="px-2 py-1 rounded-md bg-blue-100 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200">
                    Protein: {estimatedNutrition.protein}g
                  </span>
                  <span className="px-2 py-1 rounded-md bg-amber-100 dark:bg-amber-900/60 text-amber-800 dark:text-amber-200">
                    Carbs: {estimatedNutrition.carbs}g
                  </span>
                  <span className="px-2 py-1 rounded-md bg-rose-100 dark:bg-rose-900/60 text-rose-800 dark:text-rose-200">
                    Fat: {estimatedNutrition.fat}g
                  </span>
                </div>
              )}
            </div>
          )}

          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Ghi chú thêm (tùy chọn)
            </label>
            <input
              type="text"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="VD: Không cay, ăn kèm rau sống..."
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-sm outline-none"
            />
          </div>

          {/* Actions */}
          <div className="flex justify-end gap-3 pt-3 border-t border-slate-100 dark:border-slate-800 shrink-0">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2.5 rounded-xl text-sm font-semibold text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition"
            >
              Hủy
            </button>
            <button
              type="submit"
              disabled={isSubmitting || !selectedItem}
              className="px-5 py-2.5 rounded-xl text-sm font-semibold text-white bg-emerald-600 hover:bg-emerald-700 transition flex items-center gap-2 disabled:opacity-50"
            >
              {isSubmitting ? 'Đang thêm...' : 'Thêm vào thực đơn'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default AddMealPlanItemModal;
