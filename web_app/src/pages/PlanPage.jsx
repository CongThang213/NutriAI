import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Calendar,
  Plus,
  Trash2,
  CheckCircle,
  Clock,
  Sparkles,
  Utensils,
  ChefHat,
  ChevronLeft,
  ChevronRight,
  Edit2,
  RefreshCw,
  ShoppingCart,
  Flame,
  AlertCircle,
} from 'lucide-react';
import PageTransition from '../components/PageTransition';
import CreateMealPlanModal from '../components/meal_plan/CreateMealPlanModal';
import AddMealPlanItemModal from '../components/meal_plan/AddMealPlanItemModal';
import EditMealPlanItemModal from '../components/meal_plan/EditMealPlanItemModal';
import DeleteConfirmModal from '../components/meal_plan/DeleteConfirmModal';
import {
  getActiveMealPlanApi,
  getMealPlanDetailApi,
  activateMealPlanApi,
  completeMealPlanApi,
  deleteMealPlanApi,
  deleteMealPlanItemApi,
  getMealPlanShoppingListApi,
} from '../api/mealPlanApi';
import { getActiveGoalApi } from '../api/userApi';
import { getApiErrorMessage } from '../api/httpClient';
import { toApiDate, parseApiDate, addDays, isToday } from '../utils/dateUtils';

const MEAL_SECTIONS = [
  { id: 'breakfast', label: 'Bữa sáng', color: 'from-amber-500/10 to-orange-500/5 text-amber-600 dark:text-amber-400' },
  { id: 'lunch', label: 'Bữa trưa', color: 'from-emerald-500/10 to-teal-500/5 text-emerald-600 dark:text-emerald-400' },
  { id: 'dinner', label: 'Bữa tối', color: 'from-blue-500/10 to-indigo-500/5 text-blue-600 dark:text-blue-400' },
  { id: 'snack', label: 'Bữa phụ', color: 'from-purple-500/10 to-pink-500/5 text-purple-600 dark:text-purple-400' },
];

const PlanPage = () => {
  // Plan states
  const [currentPlan, setCurrentPlan] = useState(null);
  const [activeGoal, setActiveGoal] = useState(null);
  const [selectedDateStr, setSelectedDateStr] = useState(toApiDate(new Date()));

  // UI & Loading states
  const [isLoading, setIsLoading] = useState(true);
  const [pageError, setPageError] = useState('');
  const [toastMessage, setToastMessage] = useState('');

  // Modals state
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isAddItemModalOpen, setIsAddItemModalOpen] = useState(false);
  const [addItemMealType, setAddItemMealType] = useState('breakfast');
  const [editingItem, setEditingItem] = useState(null);
  const [deleteTarget, setDeleteTarget] = useState(null); // { type: 'plan' | 'item', id: string, name?: string }
  const [isDeleting, setIsDeleting] = useState(false);

  // Shopping list preview modal
  const [shoppingListModalOpen, setShoppingListModalOpen] = useState(false);
  const [shoppingListData, setShoppingListData] = useState(null);
  const [isLoadingShoppingList, setIsLoadingShoppingList] = useState(false);

  const showToast = (msg) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(''), 3500);
  };

  // Load active plan and goal
  const loadPlanData = useCallback(async () => {
    setIsLoading(true);
    setPageError('');

    try {
      const [activePlanRes, goalRes] = await Promise.allSettled([
        getActiveMealPlanApi(),
        getActiveGoalApi(),
      ]);

      const plan = activePlanRes.status === 'fulfilled' ? activePlanRes.value : null;
      setCurrentPlan(plan);

      if (goalRes.status === 'fulfilled') {
        setActiveGoal(goalRes.value);
      }

      // Sync selected date with plan date range if plan exists
      if (plan) {
        const todayStr = toApiDate(new Date());
        if (todayStr >= plan.start_date && todayStr <= plan.end_date) {
          setSelectedDateStr(todayStr);
        } else {
          setSelectedDateStr(plan.start_date);
        }
      }
    } catch (err) {
      setPageError(getApiErrorMessage(err, 'Không thể tải kế hoạch ăn uống.'));
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadPlanData();
  }, [loadPlanData]);

  // Generate array of date objects between plan.start_date and plan.end_date
  const planDays = useMemo(() => {
    if (!currentPlan) return [];
    const days = [];
    let cur = parseApiDate(currentPlan.start_date);
    const end = parseApiDate(currentPlan.end_date);

    while (cur <= end) {
      days.push({
        dateStr: toApiDate(cur),
        dateObj: new Date(cur),
        weekday: new Intl.DateTimeFormat('vi-VN', { weekday: 'short' }).format(cur),
        dayNum: cur.getDate(),
      });
      cur = addDays(cur, 1);
    }
    return days;
  }, [currentPlan]);

  // Filter items for currently selected day
  const itemsForSelectedDay = useMemo(() => {
    if (!currentPlan || !Array.isArray(currentPlan.items)) return [];
    return currentPlan.items.filter((it) => it.day_date === selectedDateStr);
  }, [currentPlan, selectedDateStr]);

  // Group items by meal type
  const itemsByMealType = useMemo(() => {
    const grouped = { breakfast: [], lunch: [], dinner: [], snack: [] };
    itemsForSelectedDay.forEach((it) => {
      const mType = grouped[it.meal_type] ? it.meal_type : 'snack';
      grouped[mType].push(it);
    });
    return grouped;
  }, [itemsForSelectedDay]);

  // Daily totals
  const dailyTotals = useMemo(() => {
    let cal = 0;
    let protein = 0;
    let carbs = 0;
    let fat = 0;

    itemsForSelectedDay.forEach((it) => {
      cal += Number(it.calories || 0);
      protein += Number(it.protein_g || 0);
      carbs += Number(it.carbs_g || 0);
      fat += Number(it.fat_g || 0);
    });

    return {
      calories: Math.round(cal),
      protein: Math.round(protein),
      carbs: Math.round(carbs),
      fat: Math.round(fat),
    };
  }, [itemsForSelectedDay]);

  // Target calories from Goal or default
  const calorieTarget = activeGoal?.daily_calorie_target || 2000;
  const calPercent = Math.min(100, Math.round((dailyTotals.calories / calorieTarget) * 100));

  // Plan actions
  const handleToggleComplete = async () => {
    if (!currentPlan) return;
    try {
      if (currentPlan.is_completed) {
        // Re-activate
        const updated = await activateMealPlanApi(currentPlan.plan_id);
        setCurrentPlan(updated);
        showToast('Đã kích hoạt lại kế hoạch ăn!');
      } else {
        const updated = await completeMealPlanApi(currentPlan.plan_id);
        setCurrentPlan(updated);
        showToast('Chúc mừng! Đã hoàn thành kế hoạch ăn uống.');
      }
    } catch (err) {
      showToast(getApiErrorMessage(err, 'Lỗi cập nhật trạng thái kế hoạch.'));
    }
  };

  const handleConfirmDelete = async () => {
    if (!deleteTarget || !currentPlan) return;
    setIsDeleting(true);

    try {
      if (deleteTarget.type === 'plan') {
        await deleteMealPlanApi(deleteTarget.id);
        setCurrentPlan(null);
        showToast('Đã xóa kế hoạch ăn uống.');
        loadPlanData();
      } else if (deleteTarget.type === 'item') {
        await deleteMealPlanItemApi(currentPlan.plan_id, deleteTarget.id);
        // Refresh plan details
        const updated = await getMealPlanDetailApi(currentPlan.plan_id);
        setCurrentPlan(updated);
        showToast('Đã xóa món ăn khỏi thực đơn.');
      }
      setDeleteTarget(null);
    } catch (err) {
      showToast(getApiErrorMessage(err, 'Không thể thực hiện xóa.'));
    } finally {
      setIsDeleting(false);
    }
  };

  const handleOpenShoppingList = async () => {
    if (!currentPlan) return;
    setIsLoadingShoppingList(true);
    setShoppingListModalOpen(true);
    try {
      const data = await getMealPlanShoppingListApi(currentPlan.plan_id);
      setShoppingListData(data);
    } catch {
      showToast('Không thể tải danh sách mua sắm.');
    } finally {
      setIsLoadingShoppingList(false);
    }
  };

  return (
    <PageTransition>
      <div className="max-w-6xl mx-auto px-4 py-8 space-y-6">
        {/* Toast Notification */}
        {toastMessage && (
          <div className="fixed bottom-6 right-6 z-50 px-4 py-3 bg-slate-900 text-white rounded-xl shadow-xl flex items-center gap-2 border border-slate-700 animate-slide-up text-sm font-medium">
            <CheckCircle className="w-4 h-4 text-emerald-400" />
            {toastMessage}
          </div>
        )}

        {/* Top Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-black text-slate-900 dark:text-white flex items-center gap-3">
              <Calendar className="w-8 h-8 text-emerald-600 dark:text-emerald-400" />
              Kế hoạch Dinh dưỡng (Meal Plan)
            </h1>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
              Lên thực đơn ăn uống khoa học, cân đối dinh dưỡng và tự động hóa danh sách đi chợ.
            </p>
          </div>

          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => setIsCreateModalOpen(true)}
              className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-sm flex items-center gap-2 transition"
            >
              <Plus className="w-4 h-4" />
              Tạo kế hoạch mới
            </button>
          </div>
        </div>

        {/* Error Banner */}
        {pageError && (
          <div className="p-4 rounded-2xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-900 flex items-center gap-3 text-rose-700 dark:text-rose-300 text-sm">
            <AlertCircle className="w-5 h-5 shrink-0" />
            <span>{pageError}</span>
          </div>
        )}

        {/* Main Content Area */}
        {isLoading ? (
          <div className="p-16 text-center text-slate-400 flex flex-col items-center justify-center gap-3">
            <RefreshCw className="w-8 h-8 animate-spin text-emerald-500" />
            <p className="text-sm font-medium">Đang tải kế hoạch dinh dưỡng của bạn...</p>
          </div>
        ) : !currentPlan ? (
          /* Empty State */
          <div className="p-12 text-center rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-5">
            <div className="w-20 h-20 mx-auto rounded-3xl bg-emerald-100 dark:bg-emerald-950/60 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shadow-inner">
              <ChefHat className="w-10 h-10" />
            </div>
            <div className="max-w-md mx-auto">
              <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                Chưa có kế hoạch ăn uống nào
              </h2>
              <p className="text-sm text-slate-500 dark:text-slate-400 mt-1.5">
                Bạn chưa thiết lập kế hoạch dinh dưỡng nào đang áp dụng. Hãy bắt đầu lên thực đơn để kiểm soát calo và đạt mục tiêu vóc dáng!
              </p>
            </div>
            <div className="flex flex-wrap items-center justify-center gap-3 pt-2">
              <button
                type="button"
                onClick={() => setIsCreateModalOpen(true)}
                className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm shadow-sm transition flex items-center gap-2"
              >
                <Plus className="w-4 h-4" />
                Lên thực đơn thủ công
              </button>
              <button
                type="button"
                onClick={() => setIsCreateModalOpen(true)}
                className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600 text-white font-semibold text-sm shadow-sm transition flex items-center gap-2"
              >
                <Sparkles className="w-4 h-4" />
                AI Sinh thực đơn thông minh
              </button>
            </div>
          </div>
        ) : (
          /* Active Plan View */
          <div className="space-y-6">
            {/* Plan Info Card */}
            <div className="p-5 sm:p-6 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="space-y-1.5">
                <div className="flex items-center gap-2.5 flex-wrap">
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {currentPlan.plan_name}
                  </h2>
                  <span
                    className={`px-3 py-1 rounded-full text-xs font-bold ${
                      currentPlan.is_completed
                        ? 'bg-blue-100 text-blue-800 dark:bg-blue-950/60 dark:text-blue-300'
                        : 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300'
                    }`}
                  >
                    {currentPlan.is_completed ? 'Đã hoàn thành' : 'Đang áp dụng'}
                  </span>
                  <span className="text-xs px-2.5 py-1 rounded-lg bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 font-medium">
                    {currentPlan.servings || 1} khẩu phần
                  </span>
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Thời gian: {currentPlan.start_date} đến {currentPlan.end_date} (
                  {planDays.length} ngày)
                </p>
              </div>

              {/* Plan Action Buttons */}
              <div className="flex items-center gap-2 flex-wrap">
                <Link
                  to={`/shopping-list?plan_id=${currentPlan.plan_id}`}
                  className="px-3.5 py-2 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 text-xs font-semibold flex items-center gap-1.5 transition"
                >
                  <ShoppingCart className="w-3.5 h-3.5 text-emerald-600" />
                  Đi chợ (Shopping List)
                </Link>

                <button
                  type="button"
                  onClick={handleToggleComplete}
                  className="px-3.5 py-2 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 hover:bg-emerald-100 dark:hover:bg-emerald-900/60 text-emerald-700 dark:text-emerald-300 text-xs font-semibold flex items-center gap-1.5 transition border border-emerald-200 dark:border-emerald-800"
                >
                  <CheckCircle className="w-3.5 h-3.5" />
                  {currentPlan.is_completed ? 'Kích hoạt lại' : 'Hoàn thành plan'}
                </button>

                <button
                  type="button"
                  onClick={() =>
                    setDeleteTarget({
                      type: 'plan',
                      id: currentPlan.plan_id,
                      name: currentPlan.plan_name,
                    })
                  }
                  className="p-2 rounded-xl text-rose-500 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition"
                  title="Xóa kế hoạch"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>

            {/* Day Selector Pills */}
            <div className="overflow-x-auto pb-2 scrollbar-none">
              <div className="flex items-center gap-2 min-w-max">
                {planDays.map((d) => {
                  const isSelected = d.dateStr === selectedDateStr;
                  const isCurToday = isToday(d.dateObj);

                  return (
                    <button
                      key={d.dateStr}
                      type="button"
                      onClick={() => setSelectedDateStr(d.dateStr)}
                      className={`px-4 py-2.5 rounded-2xl flex flex-col items-center justify-center transition border ${
                        isSelected
                          ? 'bg-emerald-600 text-white border-emerald-600 shadow-md font-bold'
                          : 'bg-white dark:bg-slate-900 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800'
                      }`}
                    >
                      <span className="text-[11px] uppercase tracking-wider opacity-80">
                        {d.weekday}
                      </span>
                      <span className="text-lg leading-tight mt-0.5">{d.dayNum}</span>
                      {isCurToday && (
                        <span className="w-1.5 h-1.5 rounded-full bg-amber-400 mt-1" />
                      )}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Daily Nutrition Summary Bar */}
            <div className="p-5 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm space-y-3">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Flame className="w-5 h-5 text-amber-500" />
                  <span className="font-bold text-slate-900 dark:text-white text-sm sm:text-base">
                    Tổng quan ngày {selectedDateStr}
                  </span>
                </div>
                <div className="text-sm font-semibold text-slate-600 dark:text-slate-300">
                  <span className="text-emerald-600 dark:text-emerald-400 font-bold text-base">
                    {dailyTotals.calories}
                  </span>{' '}
                  / {calorieTarget} kcal ({calPercent}%)
                </div>
              </div>

              {/* Progress Bar */}
              <div className="w-full bg-slate-100 dark:bg-slate-800 rounded-full h-2.5 overflow-hidden">
                <div
                  className={`h-full transition-all duration-300 ${
                    dailyTotals.calories > calorieTarget ? 'bg-rose-500' : 'bg-emerald-500'
                  }`}
                  style={{ width: `${calPercent}%` }}
                />
              </div>

              {/* Macros Breakdown */}
              <div className="grid grid-cols-3 gap-2 pt-1">
                <div className="p-2.5 rounded-xl bg-blue-50/50 dark:bg-blue-950/20 text-center">
                  <div className="text-[11px] text-blue-600 dark:text-blue-400 font-medium">
                    Protein
                  </div>
                  <div className="text-sm font-bold text-slate-900 dark:text-white">
                    {dailyTotals.protein}g
                  </div>
                </div>
                <div className="p-2.5 rounded-xl bg-amber-50/50 dark:bg-amber-950/20 text-center">
                  <div className="text-[11px] text-amber-600 dark:text-amber-400 font-medium">
                    Carbs
                  </div>
                  <div className="text-sm font-bold text-slate-900 dark:text-white">
                    {dailyTotals.carbs}g
                  </div>
                </div>
                <div className="p-2.5 rounded-xl bg-rose-50/50 dark:bg-rose-950/20 text-center">
                  <div className="text-[11px] text-rose-600 dark:text-rose-400 font-medium">
                    Fat
                  </div>
                  <div className="text-sm font-bold text-slate-900 dark:text-white">
                    {dailyTotals.fat}g
                  </div>
                </div>
              </div>
            </div>

            {/* 4 Meal Sections */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              {MEAL_SECTIONS.map((sec) => {
                const items = itemsByMealType[sec.id] || [];
                const mealCalories = items.reduce(
                  (total, it) => total + Number(it.calories || 0),
                  0
                );

                return (
                  <div
                    key={sec.id}
                    className="p-5 rounded-3xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm flex flex-col justify-between"
                  >
                    <div>
                      {/* Section Header */}
                      <div className="flex items-center justify-between mb-4">
                        <div className="flex items-center gap-2">
                          <span className={`p-2 rounded-xl bg-gradient-to-br ${sec.color}`}>
                            <Utensils className="w-4 h-4" />
                          </span>
                          <div>
                            <h3 className="font-bold text-slate-900 dark:text-white text-base">
                              {sec.label}
                            </h3>
                            <span className="text-xs text-slate-400">
                              {Math.round(mealCalories)} kcal
                            </span>
                          </div>
                        </div>

                        <button
                          type="button"
                          onClick={() => {
                            setAddItemMealType(sec.id);
                            setIsAddItemModalOpen(true);
                          }}
                          className="p-2 rounded-xl text-emerald-600 dark:text-emerald-400 hover:bg-emerald-50 dark:hover:bg-emerald-950/40 transition flex items-center gap-1 text-xs font-semibold"
                        >
                          <Plus className="w-4 h-4" />
                          Thêm món
                        </button>
                      </div>

                      {/* Items List */}
                      {items.length === 0 ? (
                        <div className="py-6 text-center text-xs text-slate-400 border border-dashed border-slate-200 dark:border-slate-800 rounded-2xl">
                          Chưa có món nào. Bấm "+ Thêm món" để chọn.
                        </div>
                      ) : (
                        <div className="space-y-2.5">
                          {items.map((it) => {
                            const isRecipe = Boolean(it.recipe_id);
                            const itemName = it.item_name || it.notes || (isRecipe ? 'Công thức' : 'Món ăn');
                            const portionText = isRecipe
                              ? `${it.quantity} phần`
                              : `${Number(it.serving_size_g || 100)}g x ${Number(it.quantity || 1)}`;

                            return (
                              <div
                                key={it.item_id}
                                className="p-3 rounded-2xl bg-slate-50 dark:bg-slate-800/60 border border-slate-100 dark:border-slate-800 flex items-center justify-between gap-3 group transition hover:border-emerald-200 dark:hover:border-emerald-900"
                              >
                                <div className="space-y-1">
                                  <div className="flex items-center gap-2">
                                    <span className="font-semibold text-slate-900 dark:text-white text-sm">
                                      {itemName}
                                    </span>
                                    <span
                                      className={`px-1.5 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider ${
                                        isRecipe
                                          ? 'bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300'
                                          : 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300'
                                      }`}
                                    >
                                      {isRecipe ? 'Recipe' : 'Food'}
                                    </span>
                                  </div>
                                  <div className="text-xs text-slate-400 flex items-center gap-2">
                                    <span>{portionText}</span>
                                    <span>•</span>
                                    <span className="text-emerald-600 dark:text-emerald-400 font-bold">
                                      {Math.round(it.calories || 0)} kcal
                                    </span>
                                    <span>•</span>
                                    <span>P: {Math.round(it.protein_g || 0)}g</span>
                                  </div>
                                </div>

                                <div className="flex items-center gap-1 opacity-80 group-hover:opacity-100 transition">
                                  <button
                                    type="button"
                                    onClick={() => setEditingItem(it)}
                                    className="p-1.5 rounded-lg text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-950/40 transition"
                                    title="Chỉnh sửa"
                                  >
                                    <Edit2 className="w-3.5 h-3.5" />
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() =>
                                      setDeleteTarget({
                                        type: 'item',
                                        id: it.item_id,
                                        name: itemName,
                                      })
                                    }
                                    className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition"
                                    title="Xóa"
                                  >
                                    <Trash2 className="w-3.5 h-3.5" />
                                  </button>
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Modals */}
        <CreateMealPlanModal
          isOpen={isCreateModalOpen}
          onClose={() => setIsCreateModalOpen(false)}
          onSuccess={(newPlan) => {
            setCurrentPlan(newPlan);
            showToast('Tạo kế hoạch ăn thành công!');
            loadPlanData();
          }}
        />

        {currentPlan && (
          <AddMealPlanItemModal
            isOpen={isAddItemModalOpen}
            onClose={() => setIsAddItemModalOpen(false)}
            planId={currentPlan.plan_id}
            planStartDate={currentPlan.start_date}
            planEndDate={currentPlan.end_date}
            defaultDate={selectedDateStr}
            defaultMealType={addItemMealType}
            onSuccess={async () => {
              const updated = await getMealPlanDetailApi(currentPlan.plan_id);
              setCurrentPlan(updated);
              showToast('Đã thêm món ăn vào thực đơn!');
            }}
          />
        )}

        {currentPlan && editingItem && (
          <EditMealPlanItemModal
            isOpen={Boolean(editingItem)}
            onClose={() => setEditingItem(null)}
            planId={currentPlan.plan_id}
            item={editingItem}
            onSuccess={async () => {
              const updated = await getMealPlanDetailApi(currentPlan.plan_id);
              setCurrentPlan(updated);
              showToast('Cập nhật món ăn thành công!');
            }}
          />
        )}

        <DeleteConfirmModal
          isOpen={Boolean(deleteTarget)}
          onClose={() => setDeleteTarget(null)}
          onConfirm={handleConfirmDelete}
          isDeleting={isDeleting}
          title={deleteTarget?.type === 'plan' ? 'Xóa kế hoạch ăn uống' : 'Xóa món ăn'}
          message={
            deleteTarget?.type === 'plan'
              ? `Bạn có chắc chắn muốn xóa kế hoạch "${deleteTarget?.name}"? Mọi món ăn trong kế hoạch sẽ bị xóa.`
              : `Bạn có chắc chắn muốn xóa món "${deleteTarget?.name}" khỏi bữa ăn?`
          }
        />

        {/* Shopping List Quick Preview Modal */}
        {shoppingListModalOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
            <div className="bg-white dark:bg-slate-900 rounded-2xl w-full max-w-lg shadow-2xl overflow-hidden border border-slate-200 dark:border-slate-800 p-5 space-y-4 max-h-[85vh] flex flex-col">
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                <div className="flex items-center gap-2">
                  <ShoppingCart className="w-5 h-5 text-emerald-600" />
                  <h3 className="font-bold text-slate-900 dark:text-white text-lg">
                    Danh sách mua sắm (Shopping List)
                  </h3>
                </div>
                <button
                  type="button"
                  onClick={() => setShoppingListModalOpen(false)}
                  className="p-1 rounded-lg text-slate-400 hover:text-slate-600"
                >
                  <span className="text-xl">×</span>
                </button>
              </div>

              <div className="flex-1 overflow-y-auto space-y-3">
                {isLoadingShoppingList ? (
                  <div className="p-8 text-center text-slate-400 flex items-center justify-center gap-2">
                    <RefreshCw className="w-4 h-4 animate-spin text-emerald-500" />
                    Đang tổng hợp danh sách nguyên liệu...
                  </div>
                ) : !shoppingListData?.shopping_list || Object.keys(shoppingListData.shopping_list).length === 0 ? (
                  <div className="p-8 text-center text-sm text-slate-400">
                    Không có nguyên liệu nào trong kế hoạch ăn này.
                  </div>
                ) : (
                  <div className="divide-y divide-slate-100 dark:divide-slate-800">
                    {Array.isArray(shoppingListData.shopping_list) ? (
                      shoppingListData.shopping_list.map((item, idx) => (
                        <div key={idx} className="py-2.5 flex items-center justify-between text-sm">
                          <span className="font-medium text-slate-800 dark:text-slate-200">
                            {item.ingredient_name || item.name}
                          </span>
                          <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60 px-2 py-1 rounded">
                            {item.quantity} {item.unit || ''}
                          </span>
                        </div>
                      ))
                    ) : (
                      Object.entries(shoppingListData.shopping_list).map(([name, val], idx) => (
                        <div key={idx} className="py-2.5 flex items-center justify-between text-sm">
                          <span className="font-medium text-slate-800 dark:text-slate-200">{name}</span>
                          <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60 px-2 py-1 rounded">
                            {typeof val === 'object' ? `${val.quantity} ${val.unit}` : String(val)}
                          </span>
                        </div>
                      ))
                    )}
                  </div>
                )}
              </div>

              <div className="pt-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between">
                <Link
                  to={`/shopping-list?plan_id=${currentPlan?.plan_id}`}
                  className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 hover:underline"
                >
                  Mở trang Đi chợ chi tiết &rarr;
                </Link>
                <button
                  type="button"
                  onClick={() => setShoppingListModalOpen(false)}
                  className="px-4 py-2 rounded-xl text-sm font-semibold bg-emerald-600 text-white hover:bg-emerald-700 transition"
                >
                  Đóng
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </PageTransition>
  );
};

export default PlanPage;
