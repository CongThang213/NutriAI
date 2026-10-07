import React, { useState } from 'react';
import { X, Calendar, Sparkles, ChefHat, Check } from 'lucide-react';
import { createMealPlanApi, generateMealPlanApi } from '../../api/mealPlanApi';
import { getApiErrorMessage } from '../../api/httpClient';

const toDateInputString = (date) => {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
};

const CreateMealPlanModal = ({ isOpen, onClose, onSuccess }) => {
  const [tab, setTab] = useState('manual'); // 'manual' or 'ai'
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  // Manual form state
  const today = new Date();
  const nextWeek = new Date();
  nextWeek.setDate(today.getDate() + 6);

  const [planName, setPlanName] = useState('Kế hoạch dinh dưỡng tuần này');
  const [startDate, setStartDate] = useState(toDateInputString(today));
  const [endDate, setEndDate] = useState(toDateInputString(nextWeek));
  const [servings, setServings] = useState(1);
  const [difficulty, setDifficulty] = useState('easy');
  const [isActive, setIsActive] = useState(true);

  // AI Generation form state
  const [aiDays, setAiDays] = useState(7);
  const [aiTags, setAiTags] = useState('healthy,quick');
  const [aiMaxCookTime, setAiMaxCookTime] = useState(45);

  if (!isOpen) return null;

  const handleManualSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (new Date(endDate) < new Date(startDate)) {
      setError('Ngày kết thúc phải sau hoặc bằng ngày bắt đầu.');
      return;
    }

    setIsSubmitting(true);
    try {
      const plan = await createMealPlanApi({
        plan_name: planName.trim(),
        start_date: startDate,
        end_date: endDate,
        servings: Number(servings) || 1,
        difficulty_level: difficulty,
        is_active: isActive,
      });
      onSuccess(plan);
      onClose();
    } catch (err) {
      setError(getApiErrorMessage(err, 'Không thể tạo kế hoạch ăn. Vui lòng thử lại.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleAiSubmit = async (e) => {
    e.preventDefault();
    setError('');

    setIsSubmitting(true);
    try {
      const plan = await generateMealPlanApi({
        plan_name: planName.trim(),
        days: Number(aiDays) || 7,
        tags: aiTags.trim() || undefined,
        max_cook_time: Number(aiMaxCookTime) || undefined,
      });
      onSuccess(plan);
      onClose();
    } catch (err) {
      setError(getApiErrorMessage(err, 'Không thể tự động sinh kế hoạch ăn. Vui lòng thử lại.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
      <div className="bg-white dark:bg-slate-900 rounded-2xl w-full max-w-lg shadow-2xl overflow-hidden border border-slate-200 dark:border-slate-800">
        {/* Header */}
        <div className="flex items-center justify-between p-5 border-b border-slate-100 dark:border-slate-800">
          <div className="flex items-center gap-2">
            <div className="p-2 bg-emerald-100 dark:bg-emerald-950/60 rounded-xl text-emerald-600 dark:text-emerald-400">
              <Calendar className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold text-slate-900 dark:text-white">
              Tạo kế hoạch ăn uống mới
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

        {/* Tab switcher */}
        <div className="flex border-b border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/50 p-1.5 gap-1.5">
          <button
            type="button"
            onClick={() => setTab('manual')}
            className={`flex-1 py-2 px-3 rounded-lg text-sm font-semibold transition flex items-center justify-center gap-2 ${
              tab === 'manual'
                ? 'bg-white dark:bg-slate-800 text-emerald-600 dark:text-emerald-400 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <ChefHat className="w-4 h-4" />
            Tạo thủ công
          </button>
          <button
            type="button"
            onClick={() => setTab('ai')}
            className={`flex-1 py-2 px-3 rounded-lg text-sm font-semibold transition flex items-center justify-center gap-2 ${
              tab === 'ai'
                ? 'bg-white dark:bg-slate-800 text-emerald-600 dark:text-emerald-400 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <Sparkles className="w-4 h-4 text-amber-500" />
            AI Tự động sinh
          </button>
        </div>

        {/* Error message */}
        {error && (
          <div className="mx-5 mt-4 p-3 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-900 text-rose-600 dark:text-rose-400 text-sm">
            {error}
          </div>
        )}

        {/* Form Content */}
        {tab === 'manual' ? (
          <form onSubmit={handleManualSubmit} className="p-5 space-y-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Tên kế hoạch *
              </label>
              <input
                type="text"
                required
                value={planName}
                onChange={(e) => setPlanName(e.target.value)}
                placeholder="VD: Thực đơn tuần 1 - Giảm mỡ"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Ngày bắt đầu *
                </label>
                <input
                  type="date"
                  required
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Ngày kết thúc *
                </label>
                <input
                  type="date"
                  required
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Khẩu phần
                </label>
                <input
                  type="number"
                  min="1"
                  max="10"
                  value={servings}
                  onChange={(e) => setServings(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Độ khó
                </label>
                <select
                  value={difficulty}
                  onChange={(e) => setDifficulty(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm"
                >
                  <option value="easy">Dễ (Easy)</option>
                  <option value="medium">Vừa (Medium)</option>
                  <option value="hard">Khó (Hard)</option>
                </select>
              </div>
            </div>

            <label className="flex items-center gap-2 cursor-pointer pt-1">
              <input
                type="checkbox"
                checked={isActive}
                onChange={(e) => setIsActive(e.target.checked)}
                className="w-4 h-4 rounded text-emerald-600 focus:ring-emerald-500 border-slate-300 dark:border-slate-700"
              />
              <span className="text-sm font-medium text-slate-700 dark:text-slate-300">
                Đặt làm kế hoạch đang hoạt động (Active Plan)
              </span>
            </label>

            <div className="flex justify-end gap-3 pt-3 border-t border-slate-100 dark:border-slate-800">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2.5 rounded-xl text-sm font-semibold text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition"
              >
                Hủy
              </button>
              <button
                type="submit"
                disabled={isSubmitting}
                className="px-5 py-2.5 rounded-xl text-sm font-semibold text-white bg-emerald-600 hover:bg-emerald-700 transition flex items-center gap-2 disabled:opacity-50"
              >
                {isSubmitting ? 'Đang tạo...' : 'Tạo kế hoạch'}
              </button>
            </div>
          </form>
        ) : (
          <form onSubmit={handleAiSubmit} className="p-5 space-y-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Tên kế hoạch *
              </label>
              <input
                type="text"
                required
                value={planName}
                onChange={(e) => setPlanName(e.target.value)}
                placeholder="VD: Kế hoạch tuần thông minh"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Số ngày cần sinh (1-14)
                </label>
                <input
                  type="number"
                  min="1"
                  max="14"
                  value={aiDays}
                  onChange={(e) => setAiDays(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                  Thời gian nấu tối đa (phút)
                </label>
                <input
                  type="number"
                  min="15"
                  step="5"
                  value={aiMaxCookTime}
                  onChange={(e) => setAiMaxCookTime(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Tags / Thói quen ăn uống (cách nhau bằng dấu phẩy)
              </label>
              <input
                type="text"
                value={aiTags}
                onChange={(e) => setAiTags(e.target.value)}
                placeholder="VD: healthy, quick, low-carb, vegetarian"
                className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white focus:ring-2 focus:ring-emerald-500 outline-none text-sm"
              />
              <p className="text-xs text-slate-500 mt-1">
                AI sẽ cân bằng calo và macro các bữa dựa trên Mục tiêu Dinh dưỡng (Goal) của bạn.
              </p>
            </div>

            <div className="flex justify-end gap-3 pt-3 border-t border-slate-100 dark:border-slate-800">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2.5 rounded-xl text-sm font-semibold text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition"
              >
                Hủy
              </button>
              <button
                type="submit"
                disabled={isSubmitting}
                className="px-5 py-2.5 rounded-xl text-sm font-semibold text-white bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 transition flex items-center gap-2 disabled:opacity-50"
              >
                <Sparkles className="w-4 h-4 text-amber-300" />
                {isSubmitting ? 'Đang phân tích & tạo...' : 'Tự động tạo kế hoạch'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
};

export default CreateMealPlanModal;
