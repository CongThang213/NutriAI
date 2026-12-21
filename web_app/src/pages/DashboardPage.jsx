import React, { useState, useEffect, useCallback } from 'react';
import {
  Flame,
  Target,
  Utensils,
  Apple,
  ChefHat,
  User,
  RefreshCw,
  AlertCircle,
  Clock,
  Coffee,
  Sun,
  Moon,
  ArrowRight,
  PlusCircle,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/useAuth';
import { getDailySummaryApi, getFoodLogsByDateApi } from '../api/foodLogApi';
import { getActiveGoalApi } from '../api/userApi';
import { getApiErrorMessage } from '../api/httpClient';

const mealLabels = {
  breakfast: { label: 'Bữa sáng', icon: Coffee, color: 'text-amber-700', bg: 'bg-amber-500/10 border-amber-500/20' },
  lunch: { label: 'Bữa trưa', icon: Sun, color: 'text-emerald-600', bg: 'bg-emerald-500/10 border-emerald-500/20' },
  dinner: { label: 'Bữa tối', icon: Moon, color: 'text-indigo-600', bg: 'bg-indigo-500/10 border-indigo-500/20' },
  snack: { label: 'Bữa phụ', icon: Apple, color: 'text-purple-600', bg: 'bg-purple-500/10 border-purple-500/20' },
};

const goalTypeLabels = {
  weight_loss: 'Giảm cân',
  weight_gain: 'Tăng cân',
  maintain: 'Duy trì cân nặng',
  healthy_lifestyle: 'Lối sống lành mạnh',
};

const getTodayDateString = () => {
  const d = new Date();
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
};

const DashboardPage = () => {
  const { user } = useAuth();

  // Dashboard states
  const [isInitialLoading, setIsInitialLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  // Section states
  const [nutrition, setNutrition] = useState({ data: null, error: null });
  const [goal, setGoal] = useState({ data: null, error: null });
  const [activity, setActivity] = useState({ data: [], error: null });

  useEffect(() => {
    let isMounted = true;

    const executeFetch = async () => {
      const today = getTodayDateString();

      // Fetch independent sections using allSettled to ensure resilience
      const [summaryResult, goalResult, logsResult] = await Promise.allSettled([
        getDailySummaryApi(today),
        getActiveGoalApi().catch((err) => {
          // Backend returns 404 when user has no active goal - this is a valid empty state
          if (err?.response?.status === 404) {
            return null;
          }
          throw err;
        }),
        getFoodLogsByDateApi(today),
      ]);

      if (!isMounted) return;

      // Update Nutrition Summary
      if (summaryResult.status === 'fulfilled') {
        setNutrition({ data: summaryResult.value, error: null });
      } else {
        setNutrition({
          data: null,
          error: getApiErrorMessage(summaryResult.reason, 'Không thể tải dữ liệu dinh dưỡng hôm nay.'),
        });
      }

      // Update Active Goal
      if (goalResult.status === 'fulfilled') {
        setGoal({ data: goalResult.value, error: null });
      } else {
        setGoal({
          data: null,
          error: getApiErrorMessage(goalResult.reason, 'Không thể tải thông tin mục tiêu.'),
        });
      }

      // Update Recent Activity
      if (logsResult.status === 'fulfilled') {
        setActivity({ data: logsResult.value || [], error: null });
      } else {
        setActivity({
          data: [],
          error: getApiErrorMessage(logsResult.reason, 'Không thể tải nhật ký món ăn gần đây.'),
        });
      }

      setIsInitialLoading(false);
      setIsRefreshing(false);
    };

    executeFetch();

    return () => {
      isMounted = false;
    };
  }, [refreshTrigger]);

  const handleRefresh = useCallback(() => {
    setIsRefreshing(true);
    setRefreshTrigger((prev) => prev + 1);
  }, []);

  // Derived user information
  const displayName = user?.full_name || user?.name || user?.email || 'bạn';
  const hour = new Date().getHours();
  const greetingTime = hour < 12 ? 'Chào buổi sáng' : hour < 18 ? 'Chào buổi chiều' : 'Chào buổi tối';
  const formattedToday = new Date().toLocaleDateString('vi-VN', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  });

  // Nutrition calculations based strictly on real backend data
  const summary = nutrition.data;
  const activeGoal = goal.data;
  const foodLogs = activity.data;

  const totalCalories = summary ? Math.round(Number(summary.total_calories || 0)) : 0;
  const totalProtein = summary ? Math.round(Number(summary.total_protein_g || 0)) : 0;
  const totalCarbs = summary ? Math.round(Number(summary.total_carbs_g || 0)) : 0;
  const totalFat = summary ? Math.round(Number(summary.total_fat_g || 0)) : 0;
  const mealCount = summary ? Number(summary.meal_count || 0) : 0;

  const calorieTarget = activeGoal?.daily_calorie_target ? Number(activeGoal.daily_calorie_target) : null;
  const remainingCalories = calorieTarget ? Math.max(0, calorieTarget - totalCalories) : null;
  const caloriePercent = calorieTarget ? Math.min(100, Math.round((totalCalories / calorieTarget) * 100)) : 0;

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* SECTION A: Welcome Section */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 p-6 sm:p-8 bg-white/90 border border-slate-200/90 rounded-3xl backdrop-blur-sm shadow-xl">
        <div className="space-y-1">
          <div className="flex items-center gap-2 text-xs font-semibold text-emerald-600 uppercase tracking-wider">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping"></span>
            <span>{greetingTime}</span>
            <span>•</span>
            <span className="text-slate-500 capitalize">{formattedToday}</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
            Xin chào, <span className="text-emerald-600">{displayName}</span>
          </h1>
          <p className="text-sm text-slate-500 max-w-xl">
            Đây là bảng điều khiển tổng quan dinh dưỡng, mục tiêu sức khỏe và nhật ký món ăn của bạn trong ngày.
          </p>
        </div>

        <div className="flex items-center gap-2 self-start sm:self-auto">
          <button
            onClick={handleRefresh}
            disabled={isRefreshing || isInitialLoading}
            className="flex items-center gap-2 px-3.5 py-2 bg-slate-100/80 hover:bg-slate-100 border border-slate-200 rounded-xl text-xs font-medium text-slate-600 hover:text-slate-900 transition-all disabled:opacity-50"
            title="Tải lại dữ liệu"
          >
            <RefreshCw size={14} className={isRefreshing ? 'animate-spin text-emerald-600' : ''} />
            <span>{isRefreshing ? 'Đang làm mới...' : 'Làm mới'}</span>
          </button>
        </div>
      </div>

      {/* SECTION B: Nutrition Overview */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Flame size={20} className="text-emerald-600" />
            <h2 className="text-lg font-bold text-slate-800">Tổng quan dinh dưỡng hôm nay</h2>
          </div>
          {summary && mealCount > 0 && (
            <span className="text-xs px-2.5 py-1 bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 font-medium rounded-full">
              {mealCount} món đã ghi nhận
            </span>
          )}
        </div>

        {/* Section error alert with retry */}
        {nutrition.error && (
          <div className="flex items-center justify-between p-4 bg-red-500/10 border border-red-500/20 rounded-2xl text-sm text-red-600">
            <div className="flex items-center gap-2">
              <AlertCircle size={18} />
              <span>{nutrition.error}</span>
            </div>
            <button
              onClick={handleRefresh}
              className="px-3 py-1 bg-red-500/20 hover:bg-red-500/30 rounded-lg text-xs font-semibold text-red-600 transition-colors"
            >
              Thử lại
            </button>
          </div>
        )}

        {/* Loading skeletons */}
        {isInitialLoading && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="p-5 bg-white border border-slate-200 rounded-2xl animate-pulse space-y-3">
                <div className="h-4 w-24 bg-slate-100 rounded"></div>
                <div className="h-8 w-32 bg-slate-100 rounded"></div>
                <div className="h-3 w-40 bg-slate-100 rounded"></div>
              </div>
            ))}
          </div>
        )}

        {/* Nutrition Cards */}
        {!isInitialLoading && !nutrition.error && (
          <div className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {/* Calories Card */}
              <div className="p-5 bg-white border border-slate-200/90 rounded-2xl shadow-sm hover:border-slate-200/80 transition-colors">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-medium text-slate-500">Năng lượng nạp vào</span>
                  <div className="p-2 bg-amber-500/10 text-amber-700 rounded-xl">
                    <Flame size={18} />
                  </div>
                </div>
                <div className="space-y-1">
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-3xl font-bold text-slate-800 tracking-tight">
                      {totalCalories.toLocaleString('vi-VN')}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">kcal</span>
                  </div>

                  {calorieTarget ? (
                    <div className="space-y-2 pt-1">
                      <div className="flex items-center justify-between text-xs text-slate-500">
                        <span>Mục tiêu: {calorieTarget.toLocaleString('vi-VN')} kcal</span>
                        <span className="text-emerald-600 font-medium">{caloriePercent}%</span>
                      </div>
                      <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                        <div
                          className="bg-emerald-500 h-full rounded-full transition-all duration-500"
                          style={{ width: `${caloriePercent}%` }}
                        ></div>
                      </div>
                      <p className="text-[11px] text-slate-500">
                        Còn lại:{' '}
                        <strong className="text-slate-700">
                          {remainingCalories?.toLocaleString('vi-VN')} kcal
                        </strong>
                      </p>
                    </div>
                  ) : (
                    <p className="text-xs text-slate-500 pt-1">Chưa đặt mục tiêu calo</p>
                  )}
                </div>
              </div>

              {/* Protein Card */}
              <div className="p-5 bg-white border border-slate-200/90 rounded-2xl shadow-sm hover:border-slate-200/80 transition-colors">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-medium text-slate-500">Chất đạm (Protein)</span>
                  <div className="p-2 bg-emerald-500/10 text-emerald-600 rounded-xl font-bold text-xs">
                    PRO
                  </div>
                </div>
                <div className="space-y-1">
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-3xl font-bold text-slate-800 tracking-tight">{totalProtein}</span>
                    <span className="text-xs font-semibold text-slate-500">g</span>
                  </div>
                  {activeGoal?.protein_target_g ? (
                    <p className="text-xs text-slate-500 pt-1">
                      Mục tiêu: <strong className="text-slate-700">{activeGoal.protein_target_g} g</strong>
                    </p>
                  ) : (
                    <p className="text-xs text-slate-500 pt-1">Chưa có chỉ tiêu đạm</p>
                  )}
                </div>
              </div>

              {/* Carbs Card */}
              <div className="p-5 bg-white border border-slate-200/90 rounded-2xl shadow-sm hover:border-slate-200/80 transition-colors">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-medium text-slate-500">Tinh bột (Carbs)</span>
                  <div className="p-2 bg-blue-500/10 text-blue-600 rounded-xl font-bold text-xs">
                    CHO
                  </div>
                </div>
                <div className="space-y-1">
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-3xl font-bold text-slate-800 tracking-tight">{totalCarbs}</span>
                    <span className="text-xs font-semibold text-slate-500">g</span>
                  </div>
                  {activeGoal?.carbs_target_g ? (
                    <p className="text-xs text-slate-500 pt-1">
                      Mục tiêu: <strong className="text-slate-700">{activeGoal.carbs_target_g} g</strong>
                    </p>
                  ) : (
                    <p className="text-xs text-slate-500 pt-1">Chưa có chỉ tiêu carbs</p>
                  )}
                </div>
              </div>

              {/* Fat Card */}
              <div className="p-5 bg-white border border-slate-200/90 rounded-2xl shadow-sm hover:border-slate-200/80 transition-colors">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-medium text-slate-500">Chất béo (Fat)</span>
                  <div className="p-2 bg-purple-500/10 text-purple-600 rounded-xl font-bold text-xs">
                    FAT
                  </div>
                </div>
                <div className="space-y-1">
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-3xl font-bold text-slate-800 tracking-tight">{totalFat}</span>
                    <span className="text-xs font-semibold text-slate-500">g</span>
                  </div>
                  {activeGoal?.fat_target_g ? (
                    <p className="text-xs text-slate-500 pt-1">
                      Mục tiêu: <strong className="text-slate-700">{activeGoal.fat_target_g} g</strong>
                    </p>
                  ) : (
                    <p className="text-xs text-slate-500 pt-1">Chưa có chỉ tiêu chất béo</p>
                  )}
                </div>
              </div>
            </div>

            {/* Empty state notice if no meal logs today */}
            {mealCount === 0 && (
              <div className="flex flex-col sm:flex-row items-center justify-between gap-3 p-4 bg-slate-50/60 border border-slate-200 rounded-2xl text-xs text-slate-500">
                <div className="flex items-center gap-2.5">
                  <Utensils size={16} className="text-slate-500 flex-shrink-0" />
                  <span>
                    <strong className="text-slate-600">Chưa có dữ liệu hôm nay:</strong> Bạn chưa ghi nhận món ăn nào cho ngày {formattedToday}.
                  </span>
                </div>
                <Link
                  to="/foods"
                  className="flex items-center gap-1.5 text-emerald-600 hover:text-emerald-600 font-medium transition-colors"
                >
                  <span>Tra cứu thực phẩm</span>
                  <ArrowRight size={13} />
                </Link>
              </div>
            )}
          </div>
        )}
      </section>

      {/* SECTION C & D: Goal Summary & Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* SECTION C: Goal Summary (1 col) */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Target size={20} className="text-emerald-600" />
              <h2 className="text-lg font-bold text-slate-800">Mục tiêu sức khỏe</h2>
            </div>
            <Link
              to="/goals"
              className="text-xs font-medium text-emerald-600 hover:text-emerald-600 flex items-center gap-1 transition-colors"
            >
              <span>{activeGoal ? 'Chi tiết' : 'Cấu hình'}</span>
              <ArrowRight size={12} />
            </Link>
          </div>

          {/* Goal error alert */}
          {goal.error && (
            <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-2xl text-xs text-red-600 space-y-2">
              <p>{goal.error}</p>
              <button
                onClick={handleRefresh}
                className="px-2.5 py-1 bg-red-500/20 hover:bg-red-500/30 rounded text-[11px] font-semibold text-red-600"
              >
                Thử lại
              </button>
            </div>
          )}

          {/* Loading skeleton */}
          {isInitialLoading && (
            <div className="p-6 bg-white border border-slate-200 rounded-3xl animate-pulse space-y-4">
              <div className="h-5 w-32 bg-slate-100 rounded"></div>
              <div className="h-10 w-full bg-slate-100 rounded"></div>
              <div className="h-4 w-48 bg-slate-100 rounded"></div>
            </div>
          )}

          {/* Goal Content */}
          {!isInitialLoading && !goal.error && (
            <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-5">
              {activeGoal ? (
                <>
                  <div className="flex items-center justify-between pb-4 border-b border-slate-200">
                    <div>
                      <span className="text-xs text-slate-500">Loại mục tiêu</span>
                      <h3 className="text-base font-bold text-slate-800">
                        {goalTypeLabels[activeGoal.goal_type] || activeGoal.goal_type}
                      </h3>
                    </div>
                    <span className="px-2.5 py-1 bg-emerald-500/15 text-emerald-600 border border-emerald-500/30 rounded-full text-xs font-semibold">
                      Đang kích hoạt
                    </span>
                  </div>

                  <div className="grid grid-cols-2 gap-3 text-xs">
                    <div className="p-3 bg-slate-50/60 rounded-xl border border-slate-200/80">
                      <span className="text-slate-500 block mb-1">Cân nặng hiện tại</span>
                      <span className="text-sm font-bold text-slate-800">
                        {activeGoal.current_weight_kg != null ? `${activeGoal.current_weight_kg} kg` : '--'}
                      </span>
                    </div>

                    <div className="p-3 bg-slate-50/60 rounded-xl border border-slate-200/80">
                      <span className="text-slate-500 block mb-1">Cân nặng mục tiêu</span>
                      <span className="text-sm font-bold text-emerald-600">
                        {activeGoal.target_weight_kg != null ? `${activeGoal.target_weight_kg} kg` : '--'}
                      </span>
                    </div>
                  </div>

                  <div className="p-3.5 bg-slate-50/60 rounded-xl border border-slate-200/80 space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-500">Mục tiêu năng lượng</span>
                      <span className="font-bold text-slate-800">
                        {activeGoal.daily_calorie_target
                          ? `${Number(activeGoal.daily_calorie_target).toLocaleString('vi-VN')} kcal/ngày`
                          : '--'}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-[11px] text-slate-500 pt-2 border-t border-slate-200">
                      <span>Phân bổ Macro:</span>
                      <span className="font-medium text-slate-600">
                        {activeGoal.protein_target_g || '--'}g P • {activeGoal.carbs_target_g || '--'}g C • {activeGoal.fat_target_g || '--'}g F
                      </span>
                    </div>
                  </div>

                  <Link
                    to="/goals"
                    className="block text-center py-2.5 px-4 bg-slate-100/80 hover:bg-slate-100 text-slate-600 hover:text-slate-900 rounded-xl text-xs font-medium transition-colors border border-slate-200/60"
                  >
                    Xem chi tiết hoặc cập nhật mục tiêu
                  </Link>
                </>
              ) : (
                /* Empty state for Goal */
                <div className="text-center py-6 space-y-3">
                  <div className="w-12 h-12 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 flex items-center justify-center mx-auto">
                    <Target size={24} />
                  </div>
                  <div className="space-y-1">
                    <h3 className="text-sm font-bold text-slate-800">Chưa thiết lập mục tiêu</h3>
                    <p className="text-xs text-slate-500 max-w-xs mx-auto leading-relaxed">
                      Bạn chưa chọn mục tiêu sức khỏe. Hãy thiết lập mục tiêu để hệ thống tính toán nhu cầu calo và macro chuẩn xác.
                    </p>
                  </div>
                  <Link
                    to="/goals"
                    className="inline-flex items-center gap-1.5 px-4 py-2 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl text-xs font-semibold transition-colors shadow-md shadow-emerald-500/20"
                  >
                    <PlusCircle size={14} />
                    <span>Thiết lập mục tiêu ngay</span>
                  </Link>
                </div>
              )}
            </div>
          )}
        </div>

        {/* SECTION D: Recent Activity (2 cols) */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Utensils size={20} className="text-emerald-600" />
              <h2 className="text-lg font-bold text-slate-800">Nhật ký món ăn hôm nay</h2>
            </div>
            {foodLogs.length > 0 && (
              <span className="text-xs text-slate-500 font-medium">
                {foodLogs.length} mục đã ghi
              </span>
            )}
          </div>

          {/* Activity error alert */}
          {activity.error && (
            <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-2xl text-xs text-red-600 space-y-2">
              <p>{activity.error}</p>
              <button
                onClick={handleRefresh}
                className="px-2.5 py-1 bg-red-500/20 hover:bg-red-500/30 rounded text-[11px] font-semibold text-red-600"
              >
                Thử lại
              </button>
            </div>
          )}

          {/* Loading skeleton */}
          {isInitialLoading && (
            <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-3 animate-pulse">
              {[1, 2, 3].map((i) => (
                <div key={i} className="h-16 bg-slate-100/60 rounded-xl"></div>
              ))}
            </div>
          )}

          {/* Recent food logs list */}
          {!isInitialLoading && !activity.error && (
            <div className="bg-white border border-slate-200 rounded-3xl p-4 sm:p-6">
              {foodLogs.length > 0 ? (
                <div className="space-y-3">
                  {foodLogs.map((log) => {
                    const meal = mealLabels[log.meal_type] || {
                      label: log.meal_type,
                      icon: Utensils,
                      color: 'text-slate-500',
                      bg: 'bg-slate-100 border-slate-200',
                    };
                    const MealIcon = meal.icon;

                    return (
                      <div
                        key={log.log_id}
                        className="flex flex-col sm:flex-row sm:items-center justify-between p-3.5 sm:p-4 rounded-2xl bg-slate-50 border border-slate-200/80 hover:border-slate-200/80 transition-all gap-3"
                      >
                        <div className="flex items-center gap-3">
                          <div className={`p-2.5 rounded-xl border ${meal.bg} ${meal.color}`}>
                            <MealIcon size={18} />
                          </div>
                          <div>
                            <h4 className="text-sm font-semibold text-slate-800 tracking-tight">
                              {log.food_name}
                            </h4>
                            <div className="flex items-center gap-2 text-xs text-slate-500 mt-0.5">
                              <span className="font-medium text-emerald-600/90">{meal.label}</span>
                              <span>•</span>
                              <span>
                                {log.serving_size_g ? `${Math.round(log.serving_size_g)}g` : '1 phần'}
                                {log.quantity && Number(log.quantity) !== 1 ? ` × ${log.quantity}` : ''}
                              </span>
                              {log.meal_time && (
                                <>
                                  <span>•</span>
                                  <span className="flex items-center gap-1 text-[11px] text-slate-500">
                                    <Clock size={11} />
                                    {String(log.meal_time).slice(0, 5)}
                                  </span>
                                </>
                              )}
                            </div>
                          </div>
                        </div>

                        <div className="flex sm:flex-col items-center sm:items-end justify-between sm:justify-center border-t sm:border-t-0 border-slate-200/60 pt-2 sm:pt-0">
                          <span className="text-sm font-bold text-emerald-600">
                            {Math.round(Number(log.calories || 0))} kcal
                          </span>
                          <span className="text-[11px] text-slate-500">
                            P: {Math.round(Number(log.protein_g || 0))}g • C: {Math.round(Number(log.carbs_g || 0))}g • F: {Math.round(Number(log.fat_g || 0))}g
                          </span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              ) : (
                /* Empty state for Activity */
                <div className="text-center py-10 space-y-3">
                  <div className="w-12 h-12 rounded-2xl bg-slate-100/60 text-slate-500 flex items-center justify-center mx-auto border border-slate-200/50">
                    <Utensils size={22} />
                  </div>
                  <div className="space-y-1">
                    <h3 className="text-sm font-bold text-slate-800">Chưa có nhật ký ăn uống hôm nay</h3>
                    <p className="text-xs text-slate-500 max-w-sm mx-auto leading-relaxed">
                      Bạn chưa thêm bữa ăn nào cho ngày hôm nay. Hãy ghi lại bữa ăn hoặc tìm kiếm thực phẩm để bắt đầu theo dõi.
                    </p>
                  </div>
                  <div className="pt-2 flex items-center justify-center gap-3">
                    <Link
                      to="/foods"
                      className="px-4 py-2 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl text-xs font-semibold transition-colors"
                    >
                      Tra cứu món ăn
                    </Link>
                    <Link
                      to="/recipes"
                      className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 hover:text-slate-900 rounded-xl text-xs font-semibold transition-colors border border-slate-200"
                    >
                      Khám phá công thức
                    </Link>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* SECTION E: Quick Navigation Shortcuts */}
      <section className="p-6 bg-white border border-slate-200 rounded-3xl space-y-4">
        <h2 className="text-sm font-bold text-slate-500 uppercase tracking-wider">Lối tắt nhanh</h2>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <Link
            to="/foods"
            className="flex items-center gap-3 p-3.5 rounded-2xl bg-slate-50 border border-slate-200/90 hover:border-emerald-500/40 hover:bg-slate-100/40 transition-all group"
          >
            <div className="p-2.5 rounded-xl bg-emerald-500/10 text-emerald-600 group-hover:scale-110 transition-transform">
              <Apple size={18} />
            </div>
            <div>
              <span className="text-xs font-semibold text-slate-800 block">Thực phẩm</span>
              <span className="text-[11px] text-slate-500">Tra cứu món ăn</span>
            </div>
          </Link>

          <Link
            to="/recipes"
            className="flex items-center gap-3 p-3.5 rounded-2xl bg-slate-50 border border-slate-200/90 hover:border-emerald-500/40 hover:bg-slate-100/40 transition-all group"
          >
            <div className="p-2.5 rounded-xl bg-blue-500/10 text-blue-600 group-hover:scale-110 transition-transform">
              <ChefHat size={18} />
            </div>
            <div>
              <span className="text-xs font-semibold text-slate-800 block">Công thức</span>
              <span className="text-[11px] text-slate-500">Gợi ý nấu ăn</span>
            </div>
          </Link>

          <Link
            to="/goals"
            className="flex items-center gap-3 p-3.5 rounded-2xl bg-slate-50 border border-slate-200/90 hover:border-emerald-500/40 hover:bg-slate-100/40 transition-all group"
          >
            <div className="p-2.5 rounded-xl bg-amber-500/10 text-amber-700 group-hover:scale-110 transition-transform">
              <Target size={18} />
            </div>
            <div>
              <span className="text-xs font-semibold text-slate-800 block">Mục tiêu</span>
              <span className="text-[11px] text-slate-500">Cấu hình calo</span>
            </div>
          </Link>

          <Link
            to="/profile"
            className="flex items-center gap-3 p-3.5 rounded-2xl bg-slate-50 border border-slate-200/90 hover:border-emerald-500/40 hover:bg-slate-100/40 transition-all group"
          >
            <div className="p-2.5 rounded-xl bg-purple-500/10 text-purple-600 group-hover:scale-110 transition-transform">
              <User size={18} />
            </div>
            <div>
              <span className="text-xs font-semibold text-slate-800 block">Hồ sơ</span>
              <span className="text-[11px] text-slate-500">Thông tin cá nhân</span>
            </div>
          </Link>
        </div>
      </section>
    </div>
  );
};

export default DashboardPage;
