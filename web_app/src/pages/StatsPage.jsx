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
  week: { label: 'Tuần', days: 7 },
  month: { label: 'Tháng', days: 30 },
};

const MACRO_COLORS = {
  protein: '#22c55e',
  carbs: '#3b82f6',
  fat: '#f59e0b',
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
  if (!value) {
    return '--';
  }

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
      getGoalProgressApi(),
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
      goalProgressResult,
      nutritionTrendsResult,
      macroDistributionResult,
      weightProgressResult,
      mealPatternsResult,
    ].find((result) => result.status === 'rejected');

    if (firstFailure?.reason) {
      setStatsError(getApiErrorMessage(firstFailure.reason, 'Khong the tai day du du lieu thong ke.'));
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

    if (!macros) {
      return [];
    }

    return [
      {
        name: 'Carbs',
        key: 'carbs',
        percent: Number(macros.carbs?.percent || 0),
        grams: Number(macros.carbs?.grams || 0),
      },
      {
        name: 'Protein',
        key: 'protein',
        percent: Number(macros.protein?.percent || 0),
        grams: Number(macros.protein?.grams || 0),
      },
      {
        name: 'Fat',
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
      <div className="min-h-screen bg-dark-900 text-white p-6 md:p-8 pb-24">
        <div className="mb-8 flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <h1 className="text-3xl font-bold">Thống kê dinh dưỡng</h1>
            <p className="mt-1 text-sm text-gray-400">Toan bo so lieu duoc lay tu analytics backend (khong dung mock data).</p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <div className="flex rounded-xl border border-dark-700 bg-dark-800 p-1">
              {Object.entries(RANGE_CONFIG).map(([key, config]) => (
                <button
                  key={key}
                  onClick={() => setTimeRange(key)}
                  className={`rounded-lg px-4 py-2 text-sm font-medium transition-colors ${timeRange === key ? 'bg-dark-700 text-white' : 'text-gray-400 hover:text-white'}`}
                >
                  {config.label}
                </button>
              ))}
            </div>

            <button
              onClick={loadStats}
              className="inline-flex items-center gap-2 rounded-xl border border-dark-700 bg-dark-800 px-4 py-2 text-sm text-gray-300 hover:text-white"
            >
              <RefreshCw size={16} />
              Tai lai
            </button>
          </div>
        </div>

        {statsError && (
          <div className="mb-6 flex items-start gap-3 rounded-xl border border-amber-500/40 bg-amber-500/10 px-4 py-3 text-sm text-amber-200">
            <AlertCircle size={16} className="mt-0.5" />
            <span>{statsError}</span>
          </div>
        )}

        {isLoading ? (
          <div className="rounded-2xl border border-dark-700 bg-dark-800/70 p-6 text-sm text-gray-300">Dang tai du lieu thong ke...</div>
        ) : (
          <>
            <div className="mb-6 flex gap-2 overflow-x-auto pb-1">
              {[
                { id: 'overview', label: 'Tong quan', icon: <BarChart3 size={16} /> },
                { id: 'nutrition', label: 'Dinh duong', icon: <Flame size={16} /> },
                { id: 'progress', label: 'Tien do', icon: <TrendingUp size={16} /> },
              ].map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-medium transition-colors ${
                    activeTab === tab.id ? 'bg-primary text-dark-900' : 'border border-dark-700 bg-dark-800 text-gray-300 hover:text-white'
                  }`}
                >
                  {tab.icon}
                  {tab.label}
                </button>
              ))}
            </div>

            {activeTab === 'overview' && (
              <>
                <div className="mb-6 grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
                  <StatCard
                    title="Calo trung binh"
                    value={averageCalories.toLocaleString('vi-VN')}
                    unit="kcal/ngay"
                    icon={<Flame size={18} className="text-orange-400" />}
                    hint={calorieTarget > 0 ? `Muc tieu: ${calorieTarget.toLocaleString('vi-VN')} kcal` : 'Chua co muc tieu calo'}
                  />
                  <StatCard
                    title="Do phu du lieu"
                    value={`${daysLogged}/7`}
                    unit="ngay co log"
                    icon={<CalendarDays size={18} className="text-cyan-400" />}
                    hint="Tong hop tu weekly summary"
                  />
                  <StatCard
                    title="Tong so bua"
                    value={totalMeals.toLocaleString('vi-VN')}
                    unit="bua"
                    icon={<Target size={18} className="text-green-400" />}
                    hint={`Range hien tai: ${RANGE_CONFIG[timeRange].label.toLowerCase()}`}
                  />
                  <StatCard
                    title="Thay doi can nang"
                    value={`${weightChange > 0 ? '+' : ''}${weightChange.toFixed(1)}`}
                    unit="kg"
                    icon={<Scale size={18} className="text-blue-400" />}
                    hint={statsData.weightProgress?.trend ? `Xu huong: ${statsData.weightProgress.trend}` : 'Khong co du lieu can nang'}
                  />
                </div>

                <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                  <div className="rounded-2xl border border-dark-700 bg-dark-800 p-5 lg:col-span-2">
                    <h3 className="mb-1 text-lg font-bold">Calo theo ngay</h3>
                    <p className="mb-4 text-xs text-gray-400">So sanh nhanh luong calo thuc te va muc tieu ngay.</p>

                    {nutritionTrendData.length === 0 ? (
                      <EmptyState message="Chua co du lieu meal log trong khoang thoi gian nay." />
                    ) : (
                      <div className="h-72">
                        <ResponsiveContainer width="100%" height="100%">
                          <BarChart data={nutritionTrendData}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                            <XAxis dataKey="date" tick={{ fill: '#9ca3af', fontSize: 12 }} axisLine={false} tickLine={false} />
                            <YAxis tick={{ fill: '#9ca3af', fontSize: 12 }} axisLine={false} tickLine={false} />
                            <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: '#374151', borderRadius: 12 }} />
                            <Bar dataKey="calories" radius={[6, 6, 0, 0]}>
                              {nutritionTrendData.map((entry, index) => (
                                <Cell
                                  key={`cal-${index}`}
                                  fill={calorieTarget > 0 && entry.calories > calorieTarget ? '#f97316' : '#22c55e'}
                                />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    )}
                  </div>

                  <div className="rounded-2xl border border-dark-700 bg-dark-800 p-5">
                    <h3 className="mb-1 text-lg font-bold">Ty le macro hom nay</h3>
                    <p className="mb-4 text-xs text-gray-400">Tong hop Protein, Carbs va Fat cua ngay hien tai.</p>

                    {macroPieData.length === 0 ? (
                      <EmptyState message="Hom nay chua co du lieu macro." />
                    ) : (
                      <>
                        <div className="h-52">
                          <ResponsiveContainer width="100%" height="100%">
                            <PieChart>
                              <Pie
                                data={macroPieData}
                                dataKey="percent"
                                nameKey="name"
                                innerRadius={55}
                                outerRadius={82}
                                paddingAngle={4}
                                stroke="none"
                              >
                                {macroPieData.map((entry) => (
                                  <Cell key={entry.key} fill={MACRO_COLORS[entry.key]} />
                                ))}
                              </Pie>
                            </PieChart>
                          </ResponsiveContainer>
                        </div>
                        <div className="space-y-2">
                          {macroPieData.map((item) => (
                            <div key={item.key} className="flex items-center justify-between text-sm">
                              <span className="inline-flex items-center gap-2 text-gray-300">
                                <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: MACRO_COLORS[item.key] }} />
                                {item.name}
                              </span>
                              <span className="text-gray-200">{item.percent.toFixed(1)}% ({item.grams.toFixed(1)}g)</span>
                            </div>
                          ))}
                        </div>
                      </>
                    )}
                  </div>
                </div>

                <div className="mt-6 rounded-2xl border border-dark-700 bg-dark-800 p-5">
                  <h3 className="mb-1 text-lg font-bold">Mau ghi log bua an</h3>
                  <p className="mb-4 text-xs text-gray-400">So lan log va ti le tung loai bua trong khoang thoi gian da chon.</p>

                  {mealPatternData.length === 0 ? (
                    <EmptyState message="Chua co du lieu meal pattern." />
                  ) : (
                    <div className="space-y-3">
                      {mealPatternData.map((meal) => (
                        <div key={meal.mealType}>
                          <div className="mb-1 flex items-center justify-between text-sm">
                            <span className="text-gray-200">{meal.label}</span>
                            <span className="text-gray-400">
                              {meal.count} log • {meal.percentage.toFixed(1)}% • {meal.avgCalories.toFixed(0)} kcal/log
                            </span>
                          </div>
                          <div className="h-2 rounded-full bg-dark-900">
                            <div className="h-full rounded-full bg-primary" style={{ width: `${Math.min(100, meal.percentage)}%` }} />
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </>
            )}

            {activeTab === 'nutrition' && (
              <div className="space-y-6">
                <div className="rounded-2xl border border-dark-700 bg-dark-800 p-5">
                  <h3 className="mb-1 text-lg font-bold">Xu huong macro theo ngay</h3>
                  <p className="mb-4 text-xs text-gray-400">So gram Protein, Carbs, Fat duoc ghi nhan moi ngay.</p>

                  {nutritionTrendData.length === 0 ? (
                    <EmptyState message="Chua co du lieu xu huong dinh duong." />
                  ) : (
                    <div className="h-72">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={nutritionTrendData}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                          <XAxis dataKey="date" tick={{ fill: '#9ca3af', fontSize: 12 }} axisLine={false} tickLine={false} />
                          <YAxis tick={{ fill: '#9ca3af', fontSize: 12 }} axisLine={false} tickLine={false} />
                          <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: '#374151', borderRadius: 12 }} />
                          <Line type="monotone" dataKey="protein" stroke={MACRO_COLORS.protein} strokeWidth={2} dot={false} />
                          <Line type="monotone" dataKey="carbs" stroke={MACRO_COLORS.carbs} strokeWidth={2} dot={false} />
                          <Line type="monotone" dataKey="fat" stroke={MACRO_COLORS.fat} strokeWidth={2} dot={false} />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  )}
                </div>

                <div className="rounded-2xl border border-dark-700 bg-dark-800 p-5">
                  <h3 className="mb-4 text-lg font-bold">Bang tong hop dinh duong</h3>
                  {nutritionTrendData.length === 0 ? (
                    <EmptyState message="Khong co dong du lieu de hien thi." />
                  ) : (
                    <div className="overflow-x-auto">
                      <table className="w-full min-w-[720px] text-sm">
                        <thead>
                          <tr className="border-b border-dark-700 text-left text-gray-400">
                            <th className="pb-3">Ngay</th>
                            <th className="pb-3">Calories</th>
                            <th className="pb-3">Protein (g)</th>
                            <th className="pb-3">Carbs (g)</th>
                            <th className="pb-3">Fat (g)</th>
                            <th className="pb-3">So bua</th>
                          </tr>
                        </thead>
                        <tbody>
                          {nutritionTrendData.map((item) => (
                            <tr key={`${item.date}-${item.calories}`} className="border-b border-dark-700/50 text-gray-200">
                              <td className="py-3">{item.date}</td>
                              <td className="py-3">{item.calories.toFixed(0)}</td>
                              <td className="py-3">{item.protein.toFixed(1)}</td>
                              <td className="py-3">{item.carbs.toFixed(1)}</td>
                              <td className="py-3">{item.fat.toFixed(1)}</td>
                              <td className="py-3">{item.meals}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>
              </div>
            )}

            {activeTab === 'progress' && (
              <div className="space-y-6">
                <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                  <StatCard
                    title="Tien do muc tieu"
                    value={`${goalProgressPercent.toFixed(1)}`}
                    unit="%"
                    icon={<TrendingUp size={18} className="text-primary" />}
                    hint={statsData.goalProgress?.status ? `Trang thai: ${statsData.goalProgress.status}` : 'Chua co goal active'}
                  />
                  <StatCard
                    title="Can nang hien tai"
                    value={statsData.goalProgress?.current_weight ? Number(statsData.goalProgress.current_weight).toFixed(1) : '--'}
                    unit="kg"
                    icon={<Scale size={18} className="text-blue-400" />}
                    hint={statsData.goalProgress?.target_weight ? `Muc tieu: ${Number(statsData.goalProgress.target_weight).toFixed(1)} kg` : 'Chua dat muc tieu can nang'}
                  />
                  <StatCard
                    title="Bam muc tieu calo"
                    value={`${Number.isFinite(calorieCoveragePercent) ? calorieCoveragePercent : 0}`}
                    unit="%"
                    icon={<Flame size={18} className="text-orange-400" />}
                    hint={calorieTarget > 0 ? `${averageCalories.toFixed(0)} / ${calorieTarget} kcal` : 'Thieu du lieu calorie target'}
                  />
                </div>

                <div className="rounded-2xl border border-dark-700 bg-dark-800 p-5">
                  <h3 className="mb-1 text-lg font-bold">Lich su can nang</h3>
                  <p className="mb-4 text-xs text-gray-400">Du lieu lay tu endpoint weight-progress.</p>

                  {weightHistoryData.length === 0 ? (
                    <EmptyState message="Chua co ban ghi can nang." />
                  ) : (
                    <div className="h-72">
                      <ResponsiveContainer width="100%" height="100%">
                        <LineChart data={weightHistoryData}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                          <XAxis dataKey="date" tick={{ fill: '#9ca3af', fontSize: 12 }} axisLine={false} tickLine={false} />
                          <YAxis tick={{ fill: '#9ca3af', fontSize: 12 }} axisLine={false} tickLine={false} domain={['auto', 'auto']} />
                          <Tooltip contentStyle={{ backgroundColor: '#111827', borderColor: '#374151', borderRadius: 12 }} />
                          <Line type="monotone" dataKey="weight" stroke="#60a5fa" strokeWidth={2.5} dot={false} />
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
  <div className="rounded-2xl border border-dark-700 bg-dark-800 p-5">
    <div className="mb-3 flex items-center justify-between">
      <div className="rounded-xl bg-dark-700 p-2">{icon}</div>
    </div>
    <p className="text-sm text-gray-400">{title}</p>
    <p className="mt-1 text-2xl font-bold text-white">
      {value}
      <span className="ml-1 text-sm font-medium text-gray-400">{unit}</span>
    </p>
    <p className="mt-2 text-xs text-gray-500">{hint}</p>
  </div>
);

const EmptyState = ({ message }) => (
  <div className="rounded-xl border border-dark-700 bg-dark-900/70 px-4 py-8 text-center text-sm text-gray-400">{message}</div>
);

export default StatsPage;
