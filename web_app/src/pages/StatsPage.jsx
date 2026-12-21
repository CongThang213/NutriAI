import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  CartesianGrid,
} from 'recharts';
import {
  AlertCircle,
  BarChart3,
  CalendarDays,
  Flame,
  RefreshCw,
  Scale,
  Target,
  TrendingUp,
  PieChart as PieIcon,
  Activity,
  Layers,
} from 'lucide-react';
import PageTransition from '../components/PageTransition';
import {
  getGoalProgressApi,
  getMacroDistributionApi,
  getMealPatternsApi,
  getNutritionTrendsApi,
  getWeeklySummaryApi,
  getWeightProgressApi,
} from '../api/analyticsApi';
import { getApiErrorMessage } from '../api/httpClient';

const RANGE_CONFIG = {
  day: { label: 'Ngày', days: 1 },
  week: { label: 'Tuần (7 ngày)', days: 7 },
  month: { label: 'Tháng (30 ngày)', days: 30 },
};

const MACRO_COLORS = {
  protein: '#3B82F6', // đạm: xanh dương
  carbs: '#F59E0B',   // tinh bột: vàng
  fat: '#EC4899',     // béo: hồng
};

const MEAL_TYPE_LABELS = {
  breakfast: 'Bữa sáng',
  lunch: 'Bữa trưa',
  dinner: 'Bữa tối',
  snack: 'Bữa phụ',
};

const toIsoDate = (date) => date.toISOString().slice(0, 10);

const getDateDaysAgo = (daysAgo) => {
  const date = new Date();
  date.setDate(date.getDate() - daysAgo);
  return toIsoDate(date);
};

const formatShortDate = (value) => {
  if (!value) return '--';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return String(value).slice(0, 10);
  }
  return new Intl.DateTimeFormat('vi-VN', {
    day: '2-digit',
    month: '2-digit',
  }).format(date);
};

const StatsPage = () => {
  const [timeRange, setTimeRange] = useState('week');
  const [activeTab, setActiveTab] = useState('overview');
  const [isLoading, setIsLoading] = useState(true);
  const [statsError, setStatsError] = useState('');
  const [statsData, setStatsData] = useState({
    weeklySummary: null,
    goalProgress: null,
    nutritionTrends: null,
    macroDistribution: null,
    weightProgress: null,
    mealPatterns: null,
  });

  const loadStats = useCallback(async () => {
    const currentConfig = RANGE_CONFIG[timeRange] || RANGE_CONFIG.week;
    const endDate = toIsoDate(new Date());
    const startDate = getDateDaysAgo(currentConfig.days - 1);

    setIsLoading(true);
    setStatsError('');

    const [
      weeklySummaryResult,
      goalProgressResult,
      nutritionTrendsResult,
      macroDistributionResult,
      weightProgressResult,
      mealPatternsResult,
    ] = await Promise.allSettled([
      getWeeklySummaryApi(),
      getGoalProgressApi().catch((err) => {
        // 404 is valid when user hasn't set an active goal yet
        if (err?.response?.status === 404) return null;
        throw err;
      }),
      getNutritionTrendsApi({ startDate, endDate, groupBy: 'day' }),
      getMacroDistributionApi(endDate),
      getWeightProgressApi(Math.max(currentConfig.days, 7)),
      getMealPatternsApi(Math.max(currentConfig.days, 7)),
    ]);

    setStatsData({
      weeklySummary: weeklySummaryResult.status === 'fulfilled' ? weeklySummaryResult.value : null,
      goalProgress: goalProgressResult.status === 'fulfilled' ? goalProgressResult.value : null,
      nutritionTrends: nutritionTrendsResult.status === 'fulfilled' ? nutritionTrendsResult.value : null,
      macroDistribution: macroDistributionResult.status === 'fulfilled' ? macroDistributionResult.value : null,
      weightProgress: weightProgressResult.status === 'fulfilled' ? weightProgressResult.value : null,
      mealPatterns: mealPatternsResult.status === 'fulfilled' ? mealPatternsResult.value : null,
    });

    const firstFailure = [
      weeklySummaryResult,
      nutritionTrendsResult,
      macroDistributionResult,
      weightProgressResult,
      mealPatternsResult,
    ].find((result) => result.status === 'rejected');

    if (firstFailure?.reason) {
      setStatsError(getApiErrorMessage(firstFailure.reason, 'Không thể tải đầy đủ dữ liệu thống kê.'));
    }

    setIsLoading(false);
  }, [timeRange]);

  useEffect(() => {
    const timerId = setTimeout(() => {
      loadStats();
    }, 0);

    return () => {
      clearTimeout(timerId);
    };
  }, [loadStats]);

  const summary = statsData.weeklySummary?.summary || {};
  const calorieTarget = Number(statsData.goalProgress?.daily_calorie_target || 0);
  const averageCalories = Number(summary.avg_daily_calories || 0);
  const daysLogged = Number(summary.days_logged || 0);
  const totalMeals = Number(summary.total_meals || 0);
  const weightChange = Number(summary.weight_change_kg ?? statsData.goalProgress?.weight_change ?? 0);
  const goalProgressPercent = Number(statsData.goalProgress?.progress_percent || 0);

  const nutritionTrendData = useMemo(() => {
    const trends = Array.isArray(statsData.nutritionTrends?.trends)
      ? statsData.nutritionTrends.trends
      : [];

    if (trends.length > 0) {
      return trends.map((item) => ({
        date: formatShortDate(item.date),
        calories: Number(item.total_calories || 0),
        protein: Number(item.total_protein_g || 0),
        carbs: Number(item.total_carbs_g || 0),
        fat: Number(item.total_fat_g || 0),
        meals: Number(item.meal_count || 0),
      }));
    }

    const fallback = Array.isArray(statsData.weeklySummary?.daily_nutrition)
      ? statsData.weeklySummary.daily_nutrition
      : [];

    return fallback.map((item) => ({
      date: formatShortDate(item.date),
      calories: Number(item.total_calories || 0),
      protein: Number(item.total_protein_g || 0),
      carbs: Number(item.total_carbs_g || 0),
      fat: Number(item.total_fat_g || 0),
      meals: Number(item.meal_count || 0),
    }));
  }, [statsData.nutritionTrends, statsData.weeklySummary]);

  const macroPieData = useMemo(() => {
    const macros = statsData.macroDistribution?.macros;
    if (!macros) return [];

    return [
      {
        name: 'Đạm (Protein)',
        key: 'protein',
        percent: Number(macros.protein?.percent || 0),
        grams: Number(macros.protein?.grams || 0),
      },
      {
        name: 'Tinh bột (Carbs)',
        key: 'carbs',
        percent: Number(macros.carbs?.percent || 0),
        grams: Number(macros.carbs?.grams || 0),
      },
      {
        name: 'Chất béo (Fat)',
        key: 'fat',
        percent: Number(macros.fat?.percent || 0),
        grams: Number(macros.fat?.grams || 0),
      },
    ];
  }, [statsData.macroDistribution]);

  const mealPatternData = useMemo(() => {
    const patterns = statsData.mealPatterns?.patterns || {};

    return Object.entries(patterns)
      .map(([mealType, value]) => ({
        mealType,
        label: MEAL_TYPE_LABELS[mealType] || mealType,
        count: Number(value?.count || 0),
        percentage: Number(value?.percentage || 0),
        avgCalories: Number(value?.avg_calories || 0),
      }))
      .sort((a, b) => b.count - a.count);
  }, [statsData.mealPatterns]);

  const weightHistoryData = useMemo(() => {
    const history = Array.isArray(statsData.weightProgress?.history) ? statsData.weightProgress.history : [];
    return history.map((entry) => ({
      date: formatShortDate(entry.date),
      weight: Number(entry.weight_kg || 0),
    }));
  }, [statsData.weightProgress]);

  const calorieCoveragePercent = calorieTarget > 0
    ? Math.round((averageCalories / calorieTarget) * 100)
    : 0;

  return (
    <PageTransition>
      <div className="max-w-7xl mx-auto space-y-8 animate-in fade-in duration-300">
        {/* Header Section */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200/80 pb-6">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <div className="w-10 h-10 rounded-2xl bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center text-white shadow-lg shadow-emerald-500/20">
                <BarChart3 className="w-5 h-5" />
              </div>
              <div>
                <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-slate-800">
                  Thống kê Dinh dưỡng Chuyên sâu
                </h1>
                <p className="text-sm text-slate-500">
                  Phân tích dữ liệu thực tế từ nhật ký ăn uống và tiến độ mục tiêu của bạn
                </p>
              </div>
            </div>
          </div>

          {/* Time range selector and refresh */}
          <div className="flex flex-wrap items-center gap-2.5">
            <div className="flex bg-white border border-slate-200 rounded-xl p-1">
              {Object.entries(RANGE_CONFIG).map(([key, config]) => (
                <button
                  key={key}
                  onClick={() => setTimeRange(key)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                    timeRange === key
                      ? 'bg-emerald-500/20 text-emerald-600 font-semibold shadow-sm'
                      : 'text-slate-500 hover:text-slate-900'
                  }`}
                >
                  {config.label}
                </button>
              ))}
            </div>

            <button
              onClick={loadStats}
              disabled={isLoading}
              className="px-3.5 py-2 bg-white hover:bg-slate-100 border border-slate-200 rounded-xl text-xs font-medium text-slate-600 hover:text-slate-900 flex items-center gap-2 transition-colors disabled:opacity-50"
              title="Tải lại dữ liệu thống kê"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin text-emerald-600' : ''}`} />
              <span>Tải lại</span>
            </button>
          </div>
        </div>

        {/* Error notification */}
        {statsError && (
          <div className="bg-amber-500/10 border border-amber-500/30 rounded-2xl p-4 text-xs font-medium text-amber-700 flex items-center gap-2.5">
            <AlertCircle className="w-4 h-4 shrink-0 text-amber-700" />
            <span>{statsError}</span>
          </div>
        )}

        {/* Tab Navigation */}
        <div className="flex gap-2 overflow-x-auto pb-1">
          {[
            { id: 'overview', label: 'Tổng quan', icon: BarChart3 },
            { id: 'nutrition', label: 'Xu hướng Dinh dưỡng', icon: Flame },
            { id: 'progress', label: 'Tiến độ Mục tiêu', icon: TrendingUp },
          ].map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-medium transition-all ${
                  isActive
                    ? 'bg-emerald-500/15 text-emerald-600 border border-emerald-500/30 font-semibold shadow-sm'
                    : 'bg-white text-slate-500 hover:text-slate-900 border border-slate-200/80'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-emerald-600' : 'text-slate-500'}`} />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>

        {/* Loading Spinner */}
        {isLoading ? (
          <div className="py-20 flex flex-col items-center justify-center text-center">
            <div className="w-10 h-10 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin mb-4" />
            <p className="text-sm text-slate-500">Đang tổng hợp dữ liệu thống kê...</p>
          </div>
        ) : (
          <>
            {/* TAB 1: OVERVIEW */}
            {activeTab === 'overview' && (
              <div className="space-y-6">
                {/* 4 Overview Stat Cards */}
                <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
                  <StatCard
                    title="Calo trung bình / ngày"
                    value={averageCalories.toLocaleString('vi-VN')}
                    unit="kcal"
                    icon={<Flame className="w-4 h-4 text-orange-700" />}
                    hint={calorieTarget > 0 ? `Mục tiêu: ${calorieTarget.toLocaleString('vi-VN')} kcal` : 'Chưa thiết lập mục tiêu calo'}
                  />
                  <StatCard
                    title="Độ phủ nhật ký"
                    value={`${daysLogged}/7`}
                    unit="ngày"
                    icon={<CalendarDays className="w-4 h-4 text-emerald-600" />}
                    hint="Số ngày đã ghi nhận trong 7 ngày qua"
                  />
                  <StatCard
                    title="Tổng số bữa ăn"
                    value={totalMeals.toLocaleString('vi-VN')}
                    unit="bữa"
                    icon={<Target className="w-4 h-4 text-teal-600" />}
                    hint={`Khoảng thời gian: ${RANGE_CONFIG[timeRange].label}`}
                  />
                  <StatCard
                    title="Biến động cân nặng"
                    value={`${weightChange > 0 ? '+' : ''}${weightChange.toFixed(1)}`}
                    unit="kg"
                    icon={<Scale className="w-4 h-4 text-blue-600" />}
                    hint={statsData.weightProgress?.trend ? `Xu hướng: ${statsData.weightProgress.trend}` : 'Chưa có ghi chép cân nặng'}
                  />
                </div>

                {/* Charts Grid */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                  {/* Calorie Trend Bar Chart */}
                  <div className="bg-white/90 border border-slate-200/80 rounded-2xl p-5 lg:col-span-2 shadow-sm">
                    <div className="flex items-center justify-between mb-4">
                      <div>
                        <h3 className="text-base font-bold text-slate-800">Năng lượng nạp vào theo ngày</h3>
                        <p className="text-xs text-slate-500">So sánh calo thực tế với mục tiêu hàng ngày</p>
                      </div>
                      <div className="flex items-center gap-3 text-xs text-slate-500">
                        <span className="flex items-center gap-1.5">
                          <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
                          Chuẩn mục tiêu
                        </span>
                        <span className="flex items-center gap-1.5">
                          <span className="w-2.5 h-2.5 rounded-full bg-orange-500" />
                          Vượt mục tiêu
                        </span>
                      </div>
                    </div>

                    {nutritionTrendData.length === 0 ? (
                      <EmptyState message="Chưa có dữ liệu nhật ký ăn uống trong khoảng thời gian này." />
                    ) : (
                      <div className="h-72">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={nutritionTrendData}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" vertical={false} />
                            <XAxis dataKey="date" tick={{ fill: '#9ca3af', fontSize: 11 }} axisLine={false} tickLine={false} />
                            <YAxis tick={{ fill: '#9ca3af', fontSize: 11 }} axisLine={false} tickLine={false} />
                            <Tooltip
                              contentStyle={{ backgroundColor: '#0b1116', borderColor: '#374151', borderRadius: 12, fontSize: 12 }}
                              formatter={(value) => [`${value} kcal`, 'Năng lượng']}
                            />
                            <Bar dataKey="calories" radius={[6, 6, 0, 0]}>
                              {nutritionTrendData.map((entry, index) => (
                                <Cell
                                  key={`cal-${index}`}
                                  fill={calorieTarget > 0 && entry.calories > calorieTarget ? '#f97316' : '#10b981'}
                                />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    )}
                  </div>

                  {/* Macro Ratio Pie Chart */}
                  <div className="bg-white/90 border border-slate-200/80 rounded-2xl p-5 shadow-sm flex flex-col justify-between">
                    <div>
                      <h3 className="text-base font-bold text-slate-800 mb-1">Tỷ lệ Đa lượng chất (Hôm nay)</h3>
                      <p className="text-xs text-slate-500 mb-4">Cân đối Đạm, Tinh bột và Chất béo</p>

                      {macroPieData.length === 0 ? (
                        <EmptyState message="Hôm nay chưa có dữ liệu dinh dưỡng." />
                      ) : (
                        <>
                          <div className="h-48">
                            <ResponsiveContainer width="100%" height="100%">
                              <PieChart>
                                <Pie
                                  data={macroPieData}
                                  dataKey="percent"
                                  nameKey="name"
                                  innerRadius={50}
                                  outerRadius={75}
                                  paddingAngle={4}
                                  stroke="none"
                                >
                                  {macroPieData.map((entry) => (
                                    <Cell key={entry.key} fill={MACRO_COLORS[entry.key]} />
                                  ))}
                                </Pie>
                                <Tooltip
                                  contentStyle={{ backgroundColor: '#0b1116', borderColor: '#374151', borderRadius: 12, fontSize: 12 }}
                                  formatter={(value, name) => [`${value}%`, name]}
                                />
                              </PieChart>
                            </ResponsiveContainer>
                          </div>

                          <div className="space-y-2 mt-2">
                            {macroPieData.map((item) => (
                              <div key={item.key} className="flex items-center justify-between text-xs">
                                <span className="inline-flex items-center gap-2 text-slate-600">
                                  <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: MACRO_COLORS[item.key] }} />
                                  {item.name}
                                </span>
                                <span className="font-semibold text-slate-800">
                                  {item.percent.toFixed(1)}% <span className="text-slate-500 font-normal">({item.grams.toFixed(1)}g)</span>
                                </span>
                              </div>
                            ))}
                          </div>
                        </>
                      )}
                    </div>
                  </div>
                </div>

                {/* Meal Patterns Breakdown */}
                <div className="bg-white/90 border border-slate-200/80 rounded-2xl p-5 shadow-sm">
                  <h3 className="text-base font-bold text-slate-800 mb-1">Phân bố Bữa ăn</h3>
                  <p className="text-xs text-slate-500 mb-4">Tần suất và năng lượng trung bình từng bữa trong chu kỳ</p>

                  {mealPatternData.length === 0 ? (
                    <EmptyState message="Chưa có dữ liệu phân bố bữa ăn." />
                  ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                      {mealPatternData.map((meal) => (
                        <div key={meal.mealType} className="bg-cream border border-slate-200 rounded-xl p-3.5">
                          <div className="flex items-center justify-between text-xs mb-1">
                            <span className="font-semibold text-slate-800">{meal.label}</span>
                            <span className="text-emerald-600 font-bold">{meal.percentage.toFixed(0)}%</span>
                          </div>
                          <div className="text-[11px] text-slate-500 mb-2">
                            {meal.count} lần ghi • ~{meal.avgCalories.toFixed(0)} kcal/bữa
                          </div>
                          <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                            <div
                              className="bg-emerald-500 h-1.5 rounded-full transition-all duration-500"
                              style={{ width: `${Math.min(100, meal.percentage)}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* TAB 2: NUTRITION TRENDS */}
            {activeTab === 'nutrition' && (
              <div className="space-y-6">
                {/* Macro Line Chart */}
                <div className="bg-white/90 border border-slate-200/80 rounded-2xl p-5 shadow-sm">
                  <div className="flex items-center justify-between mb-4">
                    <div>
                      <h3 className="text-base font-bold text-slate-800">Xu hướng Đa lượng chất theo ngày</h3>
                      <p className="text-xs text-slate-500">Số gram Protein, Carbs, Fat được ghi nhận mỗi ngày</p>
                    </div>
                    <div className="flex items-center gap-3 text-xs">
                      <span className="flex items-center gap-1 text-emerald-600">● Protein (Đạm)</span>
                      <span className="flex items-center gap-1 text-sky-600">● Carbs (Tinh bột)</span>
                      <span className="flex items-center gap-1 text-amber-700">● Fat (Chất béo)</span>
                    </div>
                  </div>

                  {nutritionTrendData.length === 0 ? (
                    <EmptyState message="Chưa có dữ liệu xu hướng dinh dưỡng." />
                  ) : (
                    <div className="h-72">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={nutritionTrendData}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" vertical={false} />
                          <XAxis dataKey="date" tick={{ fill: '#9ca3af', fontSize: 11 }} axisLine={false} tickLine={false} />
                          <YAxis tick={{ fill: '#9ca3af', fontSize: 11 }} axisLine={false} tickLine={false} />
                          <Tooltip contentStyle={{ backgroundColor: '#0b1116', borderColor: '#374151', borderRadius: 12, fontSize: 12 }} />
                          <Line type="monotone" dataKey="protein" name="Protein (g)" stroke={MACRO_COLORS.protein} strokeWidth={2.5} dot={{ r: 3 }} />
                          <Line type="monotone" dataKey="carbs" name="Carbs (g)" stroke={MACRO_COLORS.carbs} strokeWidth={2.5} dot={{ r: 3 }} />
                          <Line type="monotone" dataKey="fat" name="Fat (g)" stroke={MACRO_COLORS.fat} strokeWidth={2.5} dot={{ r: 3 }} />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  )}
                </div>

                {/* Nutrition Data Table */}
                <div className="bg-white/90 border border-slate-200/80 rounded-2xl p-5 shadow-sm">
                  <h3 className="text-base font-bold text-slate-800 mb-1">Bảng tổng hợp Nhật ký Dinh dưỡng</h3>
                  <p className="text-xs text-slate-500 mb-4">Chi tiết từng ngày được ghi nhận trong chu kỳ</p>

                  {nutritionTrendData.length === 0 ? (
                    <EmptyState message="Không có dòng dữ liệu để hiển thị." />
                  ) : (
                    <div className="overflow-x-auto">
                      <table className="w-full text-xs text-left">
                        <thead>
                          <tr className="border-b border-slate-200 text-slate-500 font-semibold uppercase tracking-wider text-[11px]">
                            <th className="pb-3">Ngày</th>
                            <th className="pb-3">Calo (kcal)</th>
                            <th className="pb-3">Protein (g)</th>
                            <th className="pb-3">Carbs (g)</th>
                            <th className="pb-3">Fat (g)</th>
                            <th className="pb-3 text-right">Số bữa</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-200/60">
                          {nutritionTrendData.map((item) => (
                            <tr key={`${item.date}-${item.calories}`} className="hover:bg-slate-100/30 transition-colors">
                              <td className="py-3 font-semibold text-slate-800">{item.date}</td>
                              <td className="py-3 font-bold text-emerald-600">{item.calories.toFixed(0)}</td>
                              <td className="py-3 text-slate-700">{item.protein.toFixed(1)}</td>
                              <td className="py-3 text-slate-700">{item.carbs.toFixed(1)}</td>
                              <td className="py-3 text-slate-700">{item.fat.toFixed(1)}</td>
                              <td className="py-3 text-right text-slate-500">{item.meals}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* TAB 3: GOAL PROGRESS */}
            {activeTab === 'progress' && (
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <StatCard
                    title="Tiến độ Hoàn thành Mục tiêu"
                    value={`${goalProgressPercent.toFixed(1)}`}
                    unit="%"
                    icon={<TrendingUp className="w-4 h-4 text-emerald-600" />}
                    hint={statsData.goalProgress?.status ? `Trạng thái: ${statsData.goalProgress.status === 'on_track' ? 'Đang đúng hướng' : 'Cần cố gắng thêm'}` : 'Chưa có mục tiêu'}
                  />
                  <StatCard
                    title="Cân nặng Hiện tại"
                    value={statsData.goalProgress?.current_weight ? Number(statsData.goalProgress.current_weight).toFixed(1) : '--'}
                    unit="kg"
                    icon={<Scale className="w-4 h-4 text-blue-600" />}
                    hint={statsData.goalProgress?.target_weight ? `Mục tiêu: ${Number(statsData.goalProgress.target_weight).toFixed(1)} kg` : 'Chưa đặt mục tiêu cân nặng'}
                  />
                  <StatCard
                    title="Đạt chuẩn Năng lượng Calo"
                    value={`${Number.isFinite(calorieCoveragePercent) ? calorieCoveragePercent : 0}`}
                    unit="%"
                    icon={<Flame className="w-4 h-4 text-orange-700" />}
                    hint={calorieTarget > 0 ? `${averageCalories.toFixed(0)} / ${calorieTarget} kcal mục tiêu` : 'Chưa có thông số calo mục tiêu'}
                  />
                </div>

                {/* Weight History Line Chart */}
                <div className="bg-white/90 border border-slate-200/80 rounded-2xl p-5 shadow-sm">
                  <h3 className="text-base font-bold text-slate-800 mb-1">Lịch sử Biến động Cân nặng</h3>
                  <p className="text-xs text-slate-500 mb-4">Theo dõi dữ liệu thực tế từ các lần ghi cân nặng</p>

                  {weightHistoryData.length === 0 ? (
                    <EmptyState message="Chưa có bản ghi cân nặng nào trong hệ thống." />
                  ) : (
                    <div className="h-72">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={weightHistoryData}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" vertical={false} />
                          <XAxis dataKey="date" tick={{ fill: '#9ca3af', fontSize: 11 }} axisLine={false} tickLine={false} />
                          <YAxis tick={{ fill: '#9ca3af', fontSize: 11 }} axisLine={false} tickLine={false} domain={['auto', 'auto']} />
                          <Tooltip
                            contentStyle={{ backgroundColor: '#0b1116', borderColor: '#374151', borderRadius: 12, fontSize: 12 }}
                            formatter={(value) => [`${value} kg`, 'Cân nặng']}
                          />
                          <Line type="monotone" dataKey="weight" name="Cân nặng" stroke="#38bdf8" strokeWidth={2.5} dot={{ r: 4, fill: '#38bdf8' }} />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  )}
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </PageTransition>
  );
};

const StatCard = ({ title, value, unit, icon, hint }) => (
  <div className="bg-white/90 border border-slate-200/80 rounded-2xl p-4 shadow-sm hover:border-slate-200/70 transition-all flex flex-col justify-between">
    <div className="flex items-center justify-between text-slate-500 mb-2">
      <span className="text-xs font-medium">{title}</span>
      <div className="w-8 h-8 rounded-xl bg-cream border border-slate-200 flex items-center justify-center">
        {icon}
      </div>
    </div>
    <div>
      <div className="flex items-baseline gap-1.5">
        <span className="text-2xl sm:text-3xl font-bold text-slate-800">{value}</span>
        <span className="text-xs font-medium text-slate-500">{unit}</span>
      </div>
      <p className="text-[11px] text-slate-500 mt-1.5 truncate">{hint}</p>
    </div>
  </div>
);

const EmptyState = ({ message }) => (
  <div className="bg-cream/60 border border-slate-200/60 rounded-xl px-4 py-12 text-center text-xs text-slate-500">
    {message}
  </div>
);

export default StatsPage;
