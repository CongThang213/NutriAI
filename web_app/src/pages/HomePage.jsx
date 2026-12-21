import React, { useEffect, useMemo, useState } from 'react';
import {
  Flame,
  Weight,
  Droplets,
  Calendar,
  Target,
  TrendingUp,
  TrendingDown,
  Clock,
  CheckCircle,
  AlertCircle,
  Apple,
  Coffee,
  Utensils,
  Moon,
  BarChart3,
  Settings,
  Plus,
  ChevronRight,
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import PageTransition from '../components/PageTransition';
import { useAuth } from '../contexts/useAuth';
import { getGoalProgressApi, getWeeklySummaryApi } from '../api/analyticsApi';
import { getDailySummaryApi } from '../api/userApi';
import { getApiErrorMessage } from '../api/httpClient';

const motivationalQuotes = [
  'Mỗi bữa ăn là một cơ hội để khỏe mạnh hơn!',
  'Hôm nay bạn sẽ làm gì để tốt hơn ngày hôm qua?',
  'Sức khỏe là tài sản quý giá nhất!',
  'Ăn uống thông minh, sống chất lượng!',
];

const mealMeta = {
  breakfast: { label: 'Bữa sáng', icon: Coffee, color: 'bg-orange-500', accent: 'text-orange-700' },
  lunch: { label: 'Bữa trưa', icon: Utensils, color: 'bg-yellow-500', accent: 'text-yellow-700' },
  dinner: { label: 'Bữa tối', icon: Moon, color: 'bg-purple-500', accent: 'text-purple-600' },
  snack: { label: 'Bữa phụ', icon: Apple, color: 'bg-blue-500', accent: 'text-blue-600' },
};

const mealOrder = ['breakfast', 'lunch', 'dinner', 'snack'];

const HomePage = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [currentTime, setCurrentTime] = useState(new Date());
  const [quoteIndex] = useState(() => Math.floor(Math.random() * motivationalQuotes.length));
  const [isLoadingDashboard, setIsLoadingDashboard] = useState(true);
  const [dashboardError, setDashboardError] = useState('');
  const [dashboardData, setDashboardData] = useState({
    weeklySummary: null,
    goalProgress: null,
    dailySummary: null,
  });

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    let active = true;

    const loadDashboardData = async () => {
      const today = new Date().toISOString().slice(0, 10);
      setIsLoadingDashboard(true);
      setDashboardError('');

      const [weeklyResult, goalResult, dailyResult] = await Promise.allSettled([
        getWeeklySummaryApi(),
        getGoalProgressApi(),
        getDailySummaryApi(today),
      ]);

      if (!active) {
        return;
      }

      setDashboardData({
        weeklySummary: weeklyResult.status === 'fulfilled' ? weeklyResult.value : null,
        goalProgress: goalResult.status === 'fulfilled' ? goalResult.value : null,
        dailySummary: dailyResult.status === 'fulfilled' ? dailyResult.value : null,
      });

      const firstFailure = [weeklyResult, goalResult, dailyResult].find((result) => result.status === 'rejected');
      if (firstFailure?.reason) {
        setDashboardError(getApiErrorMessage(firstFailure.reason, 'Khong the tai day du du lieu tong quan.'));
      }

      setIsLoadingDashboard(false);
    };

    loadDashboardData();

    return () => {
      active = false;
    };
  }, []);

  const getGreeting = () => {
    const hour = currentTime.getHours();
    if (hour < 12) return 'Chào buổi sáng';
    if (hour < 18) return 'Chào buổi chiều';
    return 'Chào buổi tối';
  };

  const hasActiveGoal = Boolean(dashboardData.goalProgress?.daily_calorie_target);
  const calorieTarget = hasActiveGoal ? Number(dashboardData.goalProgress.daily_calorie_target) : null;
  const todayCalories = Math.round(Number(dashboardData.dailySummary?.total_calories || 0));
  const caloriesDiff = calorieTarget ? todayCalories - calorieTarget : 0;
  const calorieProgress = calorieTarget ? Math.min(100, Math.round((todayCalories / calorieTarget) * 100)) : 0;

  const currentWeight = dashboardData.goalProgress?.current_weight != null
    ? Number(dashboardData.goalProgress.current_weight)
    : (dashboardData.goalProgress?.starting_weight != null
      ? Number(dashboardData.goalProgress.starting_weight)
      : null);
  const weightChange = dashboardData.goalProgress?.weight_change != null
    ? Number(dashboardData.goalProgress.weight_change)
    : null;

  const weeklySummary = dashboardData.weeklySummary?.summary;
  const weeklyCaloriesActual = Math.round(Number(weeklySummary?.avg_daily_calories || 0) * 7);
  const weeklyCaloriesTarget = calorieTarget ? calorieTarget * 7 : null;
  const weeklyDaysLogged = Number(weeklySummary?.days_logged || 0);
  const weeklyMealsCount = Number(weeklySummary?.total_meals || 0);
  const mealCountToday = Number(dashboardData.dailySummary?.meal_count || 0);
  const remainingCalories = calorieTarget ? Math.max(calorieTarget - todayCalories, 0) : null;

  const mealBreakdown = useMemo(() => {
    const breakdown = dashboardData.dailySummary?.meals_breakdown || {};

    return mealOrder.map((mealType) => ({
      mealType,
      label: mealMeta[mealType].label,
      calories: Math.round(Number(breakdown[mealType] || 0)),
      icon: mealMeta[mealType].icon,
      color: mealMeta[mealType].color,
      accent: mealMeta[mealType].accent,
      completed: Number(breakdown[mealType] || 0) > 0,
    }));
  }, [dashboardData.dailySummary]);

  const quickActions = [
    {
      title: 'Thêm bữa ăn',
      subtitle: 'Ghi nhật ký ăn uống hôm nay',
      icon: <Plus size={20} />,
      color: 'bg-green-500 hover:bg-green-600',
      action: () => navigate('/plan'),
    },
    {
      title: 'Tra cứu thực phẩm',
      subtitle: 'Xem dữ liệu dinh dưỡng món ăn',
      icon: <BarChart3 size={20} />,
      color: 'bg-blue-500 hover:bg-blue-600',
      action: () => navigate('/foods'),
    },
    {
      title: 'Khám phá công thức',
      subtitle: 'Gợi ý món ăn theo mục tiêu',
      icon: <Utensils size={20} />,
      color: 'bg-purple-500 hover:bg-purple-600',
      action: () => navigate('/recipes'),
    },
    {
      title: 'Mục tiêu dinh dưỡng',
      subtitle: 'Cấu hình mục tiêu calo & cân nặng',
      icon: <Target size={20} />,
      color: 'bg-slate-600 hover:bg-slate-500',
      action: () => navigate('/goals'),
    },
  ];

  const dataNotes = useMemo(() => {
    const notes = [];

    if (mealCountToday > 0) {
      notes.push({
        tone: 'positive',
        title: 'Đã có dữ liệu trong ngày',
        body: `Hôm nay đã ghi ${mealCountToday} bữa với tổng ${todayCalories.toLocaleString('vi-VN')} kcal.`,
      });
    } else {
      notes.push({
        tone: 'warning',
        title: 'Chưa có bữa ăn nào được ghi hôm nay',
        body: 'Bạn có thể vào trang Kế hoạch để thêm món và bắt đầu theo dõi bữa ăn.',
      });
    }

    if (weeklyDaysLogged > 0) {
      notes.push({
        tone: 'info',
        title: 'Tổng hợp 7 ngày gần nhất',
        body: `Đã ghi dữ liệu trong ${weeklyDaysLogged}/7 ngày, trung bình ${Math.round(Number(weeklySummary?.avg_daily_calories || 0)).toLocaleString('vi-VN')} kcal/ngày.`,
      });
    } else {
      notes.push({
        tone: 'info',
        title: 'Chưa có lịch sử 7 ngày',
        body: 'Dữ liệu tổng hợp tuần sẽ tự động hiển thị sau khi bạn bắt đầu ghi nhật ký món ăn.',
      });
    }

    if (dashboardData.goalProgress?.target_weight && currentWeight != null) {
      notes.push({
        tone: 'positive',
        title: 'Mục tiêu đang hoạt động',
        body: `Cân nặng hiện tại ${currentWeight.toFixed(1)} kg, mục tiêu ${Number(dashboardData.goalProgress.target_weight).toFixed(1)} kg.`,
      });
    } else if (!hasActiveGoal) {
      notes.push({
        tone: 'warning',
        title: 'Chưa thiết lập mục tiêu',
        body: 'Hãy thiết lập mục tiêu trong trang Mục tiêu để hệ thống tính toán lượng calo hàng ngày phù hợp cho bạn.',
      });
    }

    return notes;
  }, [currentWeight, dashboardData.goalProgress, hasActiveGoal, mealCountToday, todayCalories, weeklyDaysLogged, weeklySummary]);

  const stats = [
    {
      title: 'Calo hôm nay',
      value: todayCalories.toLocaleString('vi-VN'),
      target: calorieTarget ? calorieTarget.toLocaleString('vi-VN') : null,
      unit: 'kcal',
      icon: <Flame className="text-orange-500" size={24} />,
      color: 'from-orange-500 to-red-500',
      progress: calorieProgress,
      trend: calorieTarget ? `${caloriesDiff > 0 ? '+' : ''}${caloriesDiff.toLocaleString('vi-VN')} kcal` : 'Chưa đặt mục tiêu',
      trendUp: calorieTarget ? caloriesDiff <= 0 : true,
    },
    {
      title: 'Cân nặng',
      value: currentWeight != null ? currentWeight.toFixed(1) : '--',
      target: dashboardData.goalProgress?.target_weight ? Number(dashboardData.goalProgress.target_weight).toFixed(1) : null,
      unit: 'kg',
      icon: <Weight className="text-blue-500" size={24} />,
      color: 'from-blue-500 to-cyan-500',
      progress: currentWeight != null ? Math.min(100, Math.max(0, Math.round(Number(dashboardData.goalProgress?.progress_percent || 0)))) : 0,
      trend: weightChange != null ? `${weightChange > 0 ? '+' : ''}${weightChange.toFixed(1)} kg` : 'Chưa có lịch sử',
      trendUp: weightChange != null ? weightChange <= 0 : true,
    },
    {
      title: 'Bữa đã ghi',
      value: mealCountToday.toString(),
      target: '4',
      unit: 'bữa',
      icon: <Utensils className="text-cyan-500" size={24} />,
      color: 'from-cyan-500 to-blue-500',
      progress: Math.min(100, mealCountToday * 25),
      trend: weeklyMealsCount > 0 ? `${weeklyMealsCount} bữa / 7 ngày` : 'Chưa có bữa tuần này',
      trendUp: weeklyMealsCount > 0,
    },
    {
      title: 'Calo còn lại',
      value: remainingCalories != null ? remainingCalories.toLocaleString('vi-VN') : '--',
      target: calorieTarget ? calorieTarget.toLocaleString('vi-VN') : null,
      unit: 'kcal',
      icon: <Droplets className="text-green-500" size={24} />,
      color: 'from-green-500 to-emerald-500',
      progress: calorieTarget ? Math.max(0, 100 - calorieProgress) : 0,
      trend: weeklyDaysLogged > 0 ? `${weeklyDaysLogged}/7 ngày có log` : 'Chưa có log tuần này',
      trendUp: weeklyDaysLogged >= 4,
    }
  ];

  return (
    <PageTransition>
      <div className="min-h-screen bg-gradient-to-br from-white via-white to-slate-50 text-slate-800">
        {/* Hero Section */}
        <div className="relative overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-r from-primary/10 to-blue-500/10"></div>
          <div className="absolute top-0 right-0 w-96 h-96 bg-primary/5 rounded-full blur-3xl -translate-y-48 translate-x-48"></div>
          <div className="absolute bottom-0 left-0 w-96 h-96 bg-blue-500/5 rounded-full blur-3xl translate-y-48 -translate-x-48"></div>

          <div className="relative px-6 md:px-8 py-12">
            <div className="max-w-7xl mx-auto">
              <div className="text-center mb-8">
                <h1 className="text-4xl md:text-6xl font-bold mb-4 bg-gradient-to-r from-white to-gray-300 bg-clip-text text-transparent">
                  {getGreeting()}!
                </h1>
                <p className="text-xl text-slate-600 mb-2">
                  {currentTime.toLocaleDateString('vi-VN', {
                    weekday: 'long',
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric'
                  })}
                </p>
                <p className="text-lg text-primary font-medium">
                  {motivationalQuotes[quoteIndex]}
                </p>
                <p className="mt-2 text-sm text-slate-500">Xin chao, {user?.name || 'ban'}.</p>
                <p className="mt-2 text-sm text-slate-500">Tong quan nay dang dung du lieu that tu food log, goal va analytics 7 ngay.</p>
              </div>

              {/* Daily Goal Progress */}
              <div className="bg-slate-50/50 backdrop-blur-sm rounded-3xl p-8 border border-slate-200/50 mb-8">
                <div className="text-center mb-6">
                  <h2 className="text-2xl font-bold mb-2">Mục tiêu hôm nay</h2>
                  <p className="text-slate-500">Theo dõi tiến độ sức khỏe của bạn</p>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                  {stats.map((stat, index) => (
                    <div key={index} className="text-center">
                      <div className={`w-16 h-16 mx-auto mb-3 rounded-2xl bg-gradient-to-r ${stat.color} flex items-center justify-center shadow-lg`}>
                        {stat.icon}
                      </div>
                      <div className="mb-2">
                        <div className="text-2xl font-bold">{stat.value}</div>
                        {stat.target && <div className="text-sm text-slate-500">/ {stat.target} {stat.unit}</div>}
                        {!stat.target && <div className="text-sm text-slate-500">{stat.unit}</div>}
                      </div>
                      <div className="w-full bg-slate-100 rounded-full h-2 mb-2">
                        <div
                          className={`h-full rounded-full bg-gradient-to-r ${stat.color}`}
                          style={{ width: `${stat.progress}%` }}
                        ></div>
                      </div>
                      <div className={`text-sm flex items-center justify-center gap-1 ${
                        stat.trendUp ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {stat.trendUp ? <TrendingUp size={14} /> : <TrendingDown size={14} />}
                        {stat.trend}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="px-6 md:px-8 pb-8">
          <div className="max-w-7xl mx-auto">
            {dashboardError && (
              <div className="mb-6 rounded-2xl border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-sm text-amber-200">
                {dashboardError}
              </div>
            )}

            {isLoadingDashboard && (
              <div className="mb-6 rounded-2xl border border-slate-200 bg-slate-50/70 px-4 py-3 text-sm text-slate-600">
                Dang tai du lieu tong quan...
              </div>
            )}

            {/* Summary & Quick Actions */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">

              {/* Today's Meals */}
              <div className="lg:col-span-2">
                <div className="bg-slate-50/50 backdrop-blur-sm rounded-3xl p-6 border border-slate-200/50">
                  <div className="flex items-center justify-between mb-6">
                    <h2 className="text-2xl font-bold">Tổng hợp bữa ăn hôm nay</h2>
                    <div className="flex items-center gap-2 text-primary">
                      <Target size={20} />
                      <span className="text-sm font-medium">
                        {mealCountToday} bữa đã ghi
                      </span>
                    </div>
                  </div>

                  <div className="space-y-4">
                    {mealBreakdown.map((meal) => {
                      const Icon = meal.icon;
                      return (
                        <div key={meal.mealType} className={`flex items-center gap-4 p-4 rounded-2xl border transition-all ${
                          meal.completed
                            ? 'bg-green-500/10 border-green-500/20'
                            : 'bg-slate-100/50 border-slate-200'
                        }`}>
                          <div className={`p-3 rounded-xl ${meal.color} text-slate-800`}>
                            <Icon size={20} />
                          </div>

                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-1">
                              <span className="font-medium">{meal.label}</span>
                              {meal.completed ? (
                                <CheckCircle size={16} className="text-green-500" />
                              ) : (
                                <Clock size={16} className="text-slate-500" />
                              )}
                            </div>
                            <div className="text-sm text-slate-500 mb-2">
                              {meal.completed ? 'Đã có dữ liệu trong ngày' : 'Chưa ghi món nào cho bữa này'}
                            </div>
                            <div className={`text-sm font-medium ${meal.accent}`}>
                              {meal.calories} kcal
                            </div>
                          </div>

                          <button
                            onClick={() => navigate('/plan')}
                            className="px-4 py-2 bg-slate-100 text-slate-700 rounded-lg text-sm font-medium hover:bg-slate-200 transition-colors"
                          >
                            Mở kế hoạch
                          </button>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>

              {/* Quick Actions */}
              <div className="space-y-6">
                <div className="bg-slate-50/50 backdrop-blur-sm rounded-3xl p-6 border border-slate-200/50">
                  <h3 className="text-xl font-bold mb-4">Hành động nhanh</h3>

                  <div className="grid grid-cols-1 gap-3">
                    {quickActions.map((action, index) => (
                      <button
                        key={index}
                        onClick={action.action}
                        className={`p-4 rounded-2xl text-slate-800 font-medium transition-all text-left ${action.color} shadow-lg`}
                      >
                        <div className="flex items-center gap-3">
                          <div className="rounded-xl bg-white/10 p-2">{action.icon}</div>
                          <div>
                            <div className="text-sm font-semibold">{action.title}</div>
                            <div className="text-xs text-slate-800/80">{action.subtitle}</div>
                          </div>
                        </div>
                      </button>
                    ))}
                  </div>
                </div>

                <div className="bg-gradient-to-br from-primary/10 to-blue-500/10 rounded-3xl p-6 border border-primary/20">
                  <div className="flex items-center gap-2 mb-4 text-primary">
                    <Calendar size={20} />
                    <h3 className="font-bold">Tình trạng dữ liệu</h3>
                  </div>

                  <div className="space-y-3">
                    {dataNotes.map((note) => (
                      <div
                        key={note.title}
                        className={`p-3 rounded-xl border ${
                          note.tone === 'positive'
                            ? 'bg-green-500/10 border-green-500/20'
                            : note.tone === 'warning'
                              ? 'bg-yellow-500/10 border-yellow-500/20'
                              : 'bg-blue-500/10 border-blue-500/20'
                        }`}
                      >
                        <div className="flex items-start gap-3">
                          <div className={`mt-1 ${
                            note.tone === 'positive'
                              ? 'text-green-500'
                              : note.tone === 'warning'
                                ? 'text-yellow-500'
                                : 'text-blue-500'
                          }`}>
                            {note.tone === 'positive' ? <CheckCircle size={16} /> : <AlertCircle size={16} />}
                          </div>
                          <div>
                            <h4 className={`font-bold text-sm mb-1 ${
                              note.tone === 'positive'
                                ? 'text-green-600'
                                : note.tone === 'warning'
                                  ? 'text-yellow-700'
                                  : 'text-blue-600'
                            }`}>{note.title}</h4>
                            <p className="text-xs text-slate-500 leading-relaxed">{note.body}</p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-slate-50/50 backdrop-blur-sm rounded-3xl p-6 border border-slate-200/50">
              <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-6">
                <div>
                  <h3 className="text-xl font-bold">Tổng hợp 7 ngày gần nhất</h3>
                  <p className="text-sm text-slate-500">Dữ liệu này lấy từ weekly summary và mục tiêu đang hoạt động.</p>
                </div>
                <button
                  onClick={() => navigate('/stats')}
                  className="inline-flex items-center gap-2 text-primary hover:text-green-600 font-medium transition-colors"
                >
                  Mở trang thống kê
                  <ChevronRight size={16} />
                </button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="rounded-2xl border border-slate-200 bg-slate-50/70 p-5">
                  <p className="text-sm text-slate-500">Calories trung bình</p>
                  <p className="mt-2 text-3xl font-bold text-slate-800">{Math.round(Number(weeklySummary?.avg_daily_calories || 0)).toLocaleString('vi-VN')}</p>
                  <p className="mt-1 text-xs text-slate-500">Mục tiêu ngày: {calorieTarget ? `${calorieTarget.toLocaleString('vi-VN')} kcal` : 'Chưa đặt mục tiêu'}</p>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-slate-50/70 p-5">
                  <p className="text-sm text-slate-500">Số ngày có log</p>
                  <p className="mt-2 text-3xl font-bold text-slate-800">{weeklyDaysLogged}/7</p>
                  <p className="mt-1 text-xs text-slate-500">Độ phủ dữ liệu theo tuần hiện tại</p>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-slate-50/70 p-5">
                  <p className="text-sm text-slate-500">Tổng bữa đã ghi</p>
                  <p className="mt-2 text-3xl font-bold text-slate-800">{weeklyMealsCount}</p>
                  <p className="mt-1 text-xs text-slate-500">Tổng số bản ghi meal log trong 7 ngày</p>
                </div>
              </div>

              <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-50/50 p-5">
                <div className="flex items-center justify-between text-sm mb-2">
                  <span className="text-slate-500">Mức bám theo mục tiêu calo tuần</span>
                  <span className="text-slate-800">
                    {weeklyCaloriesActual.toLocaleString('vi-VN')} / {weeklyCaloriesTarget ? `${weeklyCaloriesTarget.toLocaleString('vi-VN')} kcal` : 'Chưa đặt mục tiêu'}
                  </span>
                </div>
                <div className="h-3 w-full rounded-full bg-slate-100">
                  <div className="h-full rounded-full bg-primary" style={{ width: `${weeklyCaloriesTarget ? Math.min(100, Math.round((weeklyCaloriesActual / Math.max(weeklyCaloriesTarget, 1)) * 100)) : 0}%` }} />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </PageTransition>
  );
};

export default HomePage;