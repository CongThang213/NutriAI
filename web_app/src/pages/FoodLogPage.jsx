import React, { useState, useEffect, useCallback } from 'react';
import { BookOpen, Plus, RefreshCw, AlertCircle, Sparkles, CheckCircle2 } from 'lucide-react';
import { useSearchParams } from 'react-router-dom';
import PageTransition from '../components/PageTransition';
import DateSelector from '../components/food_log/DateSelector';
import DailyNutritionSummary from '../components/food_log/DailyNutritionSummary';
import MealSection from '../components/food_log/MealSection';
import AddFoodLogModal from '../components/food_log/AddFoodLogModal';
import EditFoodLogModal from '../components/food_log/EditFoodLogModal';
import DeleteFoodLogModal from '../components/food_log/DeleteFoodLogModal';
import { getFoodLogsByDateApi, getDailySummaryApi } from '../api/foodLogApi';
import { getActiveGoalApi } from '../api/userApi';
import { getApiErrorMessage } from '../api/httpClient';
import { toApiDate } from '../utils/dateUtils';

const MEAL_TYPES = ['breakfast', 'lunch', 'dinner', 'snack'];

const FoodLogPage = () => {
  // Selected diary date (browser-local Date object)
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [searchParams, setSearchParams] = useSearchParams();

  // Data states
  const [logs, setLogs] = useState([]);
  const [summary, setSummary] = useState(null);
  const [activeGoal, setActiveGoal] = useState(null);

  // Loading & error states
  const [isLoading, setIsLoading] = useState(true);
  const [pageError, setPageError] = useState(null);

  // Toast feedback state
  const [toastMessage, setToastMessage] = useState('');

  // Modals state
  // Từ Dashboard bấm "+" ở một bữa -> mở sẵn form thêm món cho bữa đó (?add=lunch)
  const presetMeal = ['breakfast', 'lunch', 'dinner', 'snack'].includes(searchParams.get('add'))
    ? searchParams.get('add')
    : null;
  const [isAddOpen, setIsAddOpen] = useState(Boolean(presetMeal));
  const [addMealType, setAddMealType] = useState(presetMeal || 'breakfast');

  useEffect(() => {
    if (presetMeal) setSearchParams({}, { replace: true });
  }, [presetMeal, setSearchParams]);

  const [isEditOpen, setIsEditOpen] = useState(false);
  const [editingItem, setEditingItem] = useState(null);

  const [isDeleteOpen, setIsDeleteOpen] = useState(false);
  const [deletingItem, setDeletingItem] = useState(null);

  // Show transient toast
  const showToast = (message) => {
    setToastMessage(message);
    setTimeout(() => {
      setToastMessage('');
    }, 4000);
  };

  // Fetch diary logs, summary, and active goal
  const loadDiaryData = useCallback(async (date) => {
    const dateStr = toApiDate(date);
    setIsLoading(true);
    setPageError(null);

    try {
      const [logsRes, summaryRes, goalRes] = await Promise.allSettled([
        getFoodLogsByDateApi(dateStr),
        getDailySummaryApi(dateStr),
        getActiveGoalApi().catch((err) => {
          if (err?.response?.status === 404) return null;
          throw err;
        }),
      ]);

      // Process Food Logs
      if (logsRes.status === 'fulfilled') {
        setLogs(Array.isArray(logsRes.value) ? logsRes.value : []);
      } else {
        throw new Error(getApiErrorMessage(logsRes.reason, 'Không thể tải danh sách nhật ký món ăn.'));
      }

      // Process Daily Summary
      if (summaryRes.status === 'fulfilled') {
        setSummary(summaryRes.value || null);
      } else {
        throw new Error(getApiErrorMessage(summaryRes.reason, 'Không thể tải tổng kết dinh dưỡng.'));
      }

      // Process Active Goal (optional, non-blocking)
      if (goalRes.status === 'fulfilled') {
        setActiveGoal(goalRes.value || null);
      } else {
        setActiveGoal(null);
      }
    } catch (err) {
      setPageError(err.message || 'Không thể tải dữ liệu nhật ký cho ngày đã chọn.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Fetch on mount or when selectedDate changes
  useEffect(() => {
    loadDiaryData(selectedDate);
  }, [selectedDate, loadDiaryData]);

  // Modal Triggers
  const handleOpenAdd = (mealType = 'breakfast') => {
    setAddMealType(mealType);
    setIsAddOpen(true);
  };

  const handleOpenEdit = (item) => {
    setEditingItem(item);
    setIsEditOpen(true);
  };

  const handleOpenDelete = (item) => {
    setDeletingItem(item);
    setIsDeleteOpen(true);
  };

  // Success Callbacks
  const handleAddSuccess = () => {
    showToast('Đã thêm món ăn vào nhật ký thành công!');
    loadDiaryData(selectedDate);
  };

  const handleEditSuccess = () => {
    showToast('Đã cập nhật nhật ký món ăn thành công!');
    loadDiaryData(selectedDate);
  };

  const handleDeleteSuccess = () => {
    showToast('Đã xóa món ăn khỏi nhật ký.');
    loadDiaryData(selectedDate);
  };

  // Group logs by meal type
  const logsByMeal = MEAL_TYPES.reduce((acc, type) => {
    acc[type] = logs.filter((log) => log.meal_type === type);
    return acc;
  }, {});

  const totalLogsCount = logs.length;

  return (
    <PageTransition>
      <div className="space-y-6 sm:space-y-8 animate-fadeIn max-w-6xl mx-auto pb-16">
        {/* Toast Notification Banner */}
        {toastMessage && (
          <div className="fixed top-20 right-4 sm:right-8 z-50 p-4 bg-emerald-500/15 border border-emerald-500/30 backdrop-blur-md rounded-2xl shadow-xl flex items-center gap-3 text-emerald-600 text-xs sm:text-sm font-semibold animate-slideDown">
            <CheckCircle2 size={18} className="text-emerald-600 flex-shrink-0" />
            <span>{toastMessage}</span>
          </div>
        )}

        {/* Page Header Banner */}
        <div className="p-6 sm:p-8 bg-white/90 border border-slate-200/90 rounded-3xl backdrop-blur-sm shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-600 border border-emerald-500/20">
              <BookOpen size={14} />
              <span>Sổ tay Dinh dưỡng Cá nhân</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-800 tracking-tight">
              Nhật ký Dinh dưỡng
            </h1>
            <p className="text-xs sm:text-sm text-slate-500 max-w-2xl leading-relaxed">
              Theo dõi bữa ăn hàng ngày, kiểm soát calo và định lượng chất đạm, tinh bột, chất béo theo mục tiêu sức khỏe của bạn.
            </p>
          </div>

          {/* Header Action Button */}
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => handleOpenAdd('breakfast')}
              className="flex items-center gap-2 px-4 py-2.5 bg-emerald-500 hover:bg-emerald-600 text-white text-xs sm:text-sm font-bold rounded-2xl transition-all shadow-lg shadow-emerald-500/20 active:scale-95"
            >
              <Plus size={16} />
              <span>Thêm món ăn</span>
            </button>
          </div>
        </div>

        {/* Error Alert with Retry */}
        {pageError && (
          <div className="p-4 bg-red-500/10 border border-red-500/30 rounded-2xl flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-red-600 text-xs sm:text-sm">
            <div className="flex items-center gap-2.5">
              <AlertCircle size={18} className="text-red-600 flex-shrink-0" />
              <span>{pageError}</span>
            </div>
            <button
              type="button"
              onClick={() => loadDiaryData(selectedDate)}
              className="px-3.5 py-1.5 bg-red-500/20 hover:bg-red-500/30 border border-red-500/40 rounded-xl text-xs font-semibold text-slate-800 transition-colors self-start sm:self-auto"
            >
              Thử lại
            </button>
          </div>
        )}

        {/* 1. Date Selector Navigator */}
        <DateSelector
          selectedDate={selectedDate}
          onDateChange={setSelectedDate}
          isLoading={isLoading}
        />

        {/* 2. Daily Nutrition Summary Cards */}
        <DailyNutritionSummary
          summary={summary}
          activeGoal={activeGoal}
          isLoading={isLoading}
        />

        {/* 3. Empty Entire Day Notice */}
        {!isLoading && totalLogsCount === 0 && (
          <div className="p-8 rounded-3xl border border-dashed border-slate-200 bg-white/50 text-center space-y-3">
            <div className="w-12 h-12 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 mx-auto flex items-center justify-center">
              <Sparkles size={24} />
            </div>
            <h3 className="text-base font-bold text-slate-800">Chưa có món ăn nào được ghi lại</h3>
            <p className="text-xs text-slate-500 max-w-md mx-auto">
              Bạn chưa ghi nhận bữa ăn nào cho ngày này. Hãy bấm nút dưới đây để tìm kiếm thực phẩm và bắt đầu theo dõi dinh dưỡng.
            </p>
            <button
              type="button"
              onClick={() => handleOpenAdd('breakfast')}
              className="inline-flex items-center gap-2 px-4 py-2 bg-emerald-500 hover:bg-emerald-600 text-white text-xs font-bold rounded-xl transition-all shadow-md shadow-emerald-500/20 active:scale-95 mt-2"
            >
              <Plus size={14} />
              <span>Ghi nhật ký ngay</span>
            </button>
          </div>
        )}

        {/* 4. Meal Sections (Breakfast, Lunch, Dinner, Snack) */}
        <div className="space-y-6">
          {MEAL_TYPES.map((type) => (
            <MealSection
              key={type}
              mealType={type}
              items={logsByMeal[type]}
              onAddFood={handleOpenAdd}
              onEditFood={handleOpenEdit}
              onDeleteFood={handleOpenDelete}
            />
          ))}
        </div>

        {/* Modals */}
        <AddFoodLogModal
          isOpen={isAddOpen}
          onClose={() => setIsAddOpen(false)}
          initialMealType={addMealType}
          selectedDate={selectedDate}
          onSuccess={handleAddSuccess}
        />

        <EditFoodLogModal
          isOpen={isEditOpen}
          onClose={() => {
            setIsEditOpen(false);
            setEditingItem(null);
          }}
          item={editingItem}
          onSuccess={handleEditSuccess}
        />

        <DeleteFoodLogModal
          isOpen={isDeleteOpen}
          onClose={() => {
            setIsDeleteOpen(false);
            setDeletingItem(null);
          }}
          item={deletingItem}
          onSuccess={handleDeleteSuccess}
        />
      </div>
    </PageTransition>
  );
};

export default FoodLogPage;
