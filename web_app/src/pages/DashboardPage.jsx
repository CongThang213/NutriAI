import React, { useCallback, useEffect, useState } from 'react';
import { Apple, Coffee, Droplets, Moon, Plus, RefreshCw, Sparkles, Sun, Target } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/useAuth';
import { getDailySummaryApi, getFoodLogsByDateApi } from '../api/foodLogApi';
import { getActiveGoalApi } from '../api/userApi';
import { addWaterLogApi, getWaterSummaryApi } from '../api/chatApi';
import FoodThumb from '../components/FoodThumb';
import { getApiErrorMessage } from '../api/httpClient';

const MEALS = [
  { key: 'breakfast', label: 'Bữa sáng', icon: Coffee, tint: 'bg-amber-50 text-amber-600' },
  { key: 'lunch', label: 'Bữa trưa', icon: Sun, tint: 'bg-emerald-50 text-emerald-600' },
  { key: 'dinner', label: 'Bữa tối', icon: Moon, tint: 'bg-indigo-50 text-indigo-600' },
  { key: 'snack', label: 'Bữa phụ', icon: Apple, tint: 'bg-pink-50 text-pink-600' },
];

// Màu cố định cho từng nhóm chất (khớp token `macro` trong tailwind.config.js)
const MACROS = [
  { key: 'protein', label: 'Đạm', color: '#3B82F6', soft: 'bg-blue-50', targetKey: 'protein_target_g', totalKey: 'total_protein_g' },
  { key: 'carbs', label: 'Tinh bột', color: '#F59E0B', soft: 'bg-amber-50', targetKey: 'carbs_target_g', totalKey: 'total_carbs_g' },
  { key: 'fat', label: 'Chất béo', color: '#EC4899', soft: 'bg-pink-50', targetKey: 'fat_target_g', totalKey: 'total_fat_g' },
];

const GOAL_LABELS = {
  weight_loss: 'Giảm cân',
  weight_gain: 'Tăng cân',
  maintain: 'Duy trì cân nặng',
  healthy_lifestyle: 'Lối sống lành mạnh',
};

const todayString = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
};

const num = (v) => Math.round(Number(v || 0));

// Vòng tiến độ calo: xanh khi trong mục tiêu, chuyển cam/mật ong khi vượt (không dùng đỏ gắt)
const CalorieRing = ({ consumed, target }) => {
  const size = 176;
  const stroke = 14;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const ratio = target ? consumed / target : 0;
  const over = ratio > 1;
  const color = over ? '#F59E0B' : '#10B981';
  const offset = circumference * (1 - Math.min(ratio, 1));

  return (
    <div className="relative shrink-0" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="#F1F5F9" strokeWidth={stroke} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{ transition: 'stroke-dashoffset 0.8s ease, stroke 0.3s' }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <span className="text-3xl font-extrabold text-slate-800">{consumed}</span>
        <span className="text-xs text-slate-500">{target ? `/ ${target} kcal` : 'kcal hôm nay'}</span>
      </div>
    </div>
  );
};

const MacroBar = ({ macro, value, target }) => {
  const pct = target ? Math.min(100, (value / target) * 100) : 0;
  return (
    <div className="space-y-1.5">
      <div className="flex items-baseline justify-between">
        <span className="flex items-center gap-2 text-sm font-medium text-slate-600">
          <span className="h-2.5 w-2.5 rounded-full" style={{ background: macro.color }} />
          {macro.label}
        </span>
        <span className="text-sm text-slate-500">
          <b className="text-lg font-bold text-slate-800">{value}</b>
          {target ? ` / ${target}g` : 'g'}
        </span>
      </div>
      <div className={`h-2 overflow-hidden rounded-full ${macro.soft}`}>
        <div
          className="h-full rounded-full transition-all duration-700"
          style={{ width: `${target ? pct : 0}%`, background: macro.color }}
        />
      </div>
    </div>
  );
};

const DashboardPage = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');
  const [summary, setSummary] = useState(null);
  const [goal, setGoal] = useState(null);
  const [logs, setLogs] = useState([]);
  const [water, setWater] = useState(null);
  const [waterBusy, setWaterBusy] = useState(false);

  const load = useCallback(async () => {
    const today = todayString();
    const [s, g, l, w] = await Promise.allSettled([
      getDailySummaryApi(today),
      getActiveGoalApi().catch((err) => {
        if (err?.response?.status === 404) return null; // chưa có mục tiêu là trạng thái hợp lệ
        throw err;
      }),
      getFoodLogsByDateApi(today),
      getWaterSummaryApi(),
    ]);
    setSummary(s.status === 'fulfilled' ? s.value : null);
    setGoal(g.status === 'fulfilled' ? g.value : null);
    setLogs(l.status === 'fulfilled' ? l.value || [] : []);
    setWater(w.status === 'fulfilled' ? w.value : null);
    const failed = [s, l].find((r) => r.status === 'rejected');
    setError(failed ? getApiErrorMessage(failed.reason, 'Không tải được dữ liệu hôm nay.') : '');
    setLoading(false);
    setRefreshing(false);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const refresh = () => {
    setRefreshing(true);
    load();
  };

  const addWater = async (ml) => {
    setWaterBusy(true);
    try {
      const res = await addWaterLogApi(ml);
      setWater((w) => ({
        ...(w || {}),
        total_water_ml: res.total_water_ml,
        daily_target_ml: res.daily_target_ml,
        remaining_ml: res.remaining_ml,
        completion_percent: res.daily_target_ml ? (res.total_water_ml / res.daily_target_ml) * 100 : 0,
      }));
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không ghi được lượng nước.'));
    } finally {
      setWaterBusy(false);
    }
  };

  const displayName = user?.full_name || user?.name || user?.email || 'bạn';
  const hour = new Date().getHours();
  const greeting = hour < 12 ? 'Chào buổi sáng' : hour < 18 ? 'Chào buổi chiều' : 'Chào buổi tối';
  const dateLabel = new Date().toLocaleDateString('vi-VN', { weekday: 'long', day: 'numeric', month: 'long' });

  const consumed = num(summary?.total_calories);
  const target = goal?.daily_calorie_target ? Number(goal.daily_calorie_target) : null;
  const remaining = target ? target - consumed : null;
  const ratio = target ? consumed / target : 0;
  const waterPct = water?.daily_target_ml ? Math.min(100, (water.total_water_ml / water.daily_target_ml) * 100) : 0;

  // Lời khen nhẹ khi đạt mục tiêu
  let praise = '';
  if (target && consumed > 0 && ratio >= 0.9 && ratio <= 1.1) praise = 'Tuyệt vời! Bạn đang ăn đúng mục tiêu calo hôm nay.';
  else if (water?.daily_target_ml && water.total_water_ml >= water.daily_target_ml) praise = 'Giỏi quá! Bạn đã uống đủ nước hôm nay.';

  const logsByMeal = (key) => logs.filter((l) => l.meal_type === key);

  if (loading) {
    return <div className="py-24 text-center text-sm text-slate-400">Đang tải bảng điều khiển...</div>;
  }

  return (
    <div className="animate-fadeIn space-y-6">
      {/* Lời chào */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-slate-500 first-letter:uppercase">
            {greeting} · {dateLabel}
          </p>
          <h1 className="text-2xl font-extrabold text-slate-800 sm:text-3xl">
            Xin chào, <span className="text-emerald-600">{displayName}</span>
          </h1>
        </div>
        <button
          type="button"
          onClick={refresh}
          disabled={refreshing}
          className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-medium text-slate-600 hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw size={14} className={refreshing ? 'animate-spin text-emerald-600' : ''} />
          Làm mới
        </button>
      </div>

      {error && <p className="rounded-2xl bg-amber-50 px-4 py-3 text-sm text-amber-700">{error}</p>}

      {praise && (
        <div className="flex animate-pop items-center gap-3 rounded-2xl border border-amber-200 bg-gradient-to-r from-amber-50 to-orange-50 px-5 py-3.5 text-sm font-semibold text-amber-800">
          <Sparkles size={18} className="text-amber-500" />
          {praise}
        </div>
      )}

      {/* 1. Mục tiêu calo */}
      <section className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
        <div className="flex flex-col items-center gap-8 sm:flex-row">
          <CalorieRing consumed={consumed} target={target} />
          <div className="w-full flex-1 space-y-4 text-center sm:text-left">
            {target ? (
              <>
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                    Mục tiêu: {GOAL_LABELS[goal.goal_type] || 'Sức khỏe'}
                  </p>
                  <p className="mt-1 text-2xl font-extrabold text-slate-800">
                    {remaining >= 0 ? (
                      <>
                        Còn <span className="text-emerald-600">{remaining}</span> kcal
                      </>
                    ) : (
                      <>
                        Vượt <span className="text-amber-600">{Math.abs(remaining)}</span> kcal
                      </>
                    )}
                  </p>
                  <p className="text-sm text-slate-500">
                    {remaining >= 0 ? 'bạn có thể ăn thêm hôm nay.' : 'so với mục tiêu — cân đối lại bữa sau nhé.'}
                  </p>
                </div>
                <div className="h-2.5 overflow-hidden rounded-full bg-slate-100">
                  <div
                    className={`h-full rounded-full transition-all duration-700 ${ratio > 1 ? 'bg-amber-400' : 'bg-emerald-500'}`}
                    style={{ width: `${Math.min(100, ratio * 100)}%` }}
                  />
                </div>
              </>
            ) : (
              <>
                <p className="text-lg font-bold text-slate-800">Chưa thiết lập mục tiêu</p>
                <p className="text-sm text-slate-500">
                  Đặt mục tiêu để hệ thống tính nhu cầu calo và macro phù hợp với bạn.
                </p>
                <Link
                  to="/goals"
                  className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-white hover:bg-emerald-600"
                >
                  <Target size={16} /> Thiết lập mục tiêu
                </Link>
              </>
            )}
          </div>
        </div>
      </section>

      {/* 2. Macro và nước */}
      <section className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-5 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-2">
          <h2 className="text-base font-bold text-slate-800">Dinh dưỡng hôm nay</h2>
          <div className="grid gap-5 sm:grid-cols-3">
            {MACROS.map((m) => (
              <MacroBar key={m.key} macro={m} value={num(summary?.[m.totalKey])} target={goal?.[m.targetKey] ? Number(goal[m.targetKey]) : null} />
            ))}
          </div>
        </div>

        <div className="space-y-4 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-bold text-slate-800">
              <Droplets size={18} className="text-cyan-500" /> Nước uống
            </h2>
            <span className="text-xs text-slate-400">{Math.round(waterPct)}%</span>
          </div>
          <p className="text-2xl font-extrabold text-slate-800">
            {water?.total_water_ml ?? 0}
            <span className="text-sm font-medium text-slate-400"> / {water?.daily_target_ml ?? 2000} ml</span>
          </p>
          <div className="h-2.5 overflow-hidden rounded-full bg-cyan-50">
            <div className="h-full rounded-full bg-cyan-400 transition-all duration-700" style={{ width: `${waterPct}%` }} />
          </div>
          <div className="flex gap-2">
            {[250, 500].map((ml) => (
              <button
                key={ml}
                type="button"
                disabled={waterBusy}
                onClick={() => addWater(ml)}
                className="flex-1 rounded-xl border border-cyan-200 bg-cyan-50 py-2 text-sm font-semibold text-cyan-700 hover:bg-cyan-100 disabled:opacity-50"
              >
                + {ml} ml
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* 3. Bữa ăn */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-800">Bữa ăn hôm nay</h2>
          <Link to="/food-logs" className="text-sm font-semibold text-emerald-600 hover:text-emerald-700">
            Xem nhật ký →
          </Link>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          {MEALS.map((meal) => {
            const items = logsByMeal(meal.key);
            const kcal = items.reduce((sum, l) => sum + num(l.calories), 0);
            const Icon = meal.icon;
            return (
              <div key={meal.key} className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <span className={`flex h-10 w-10 items-center justify-center rounded-2xl ${meal.tint}`}>
                      <Icon size={20} />
                    </span>
                    <div>
                      <p className="font-bold text-slate-800">{meal.label}</p>
                      <p className="text-xs text-slate-500">{items.length ? `${kcal} kcal` : 'Chưa ghi'}</p>
                    </div>
                  </div>
                  <Link
                    to={`/food-logs?add=${meal.key}`}
                    aria-label={`Thêm món cho ${meal.label}`}
                    className="flex h-9 w-9 items-center justify-center rounded-full bg-amber-400 text-white shadow-sm transition hover:bg-amber-500"
                  >
                    <Plus size={18} />
                  </Link>
                </div>
                {items.length > 0 && (
                  <ul className="mt-4 space-y-2 border-t border-slate-100 pt-3">
                    {items.map((l) => (
                      <li key={l.log_id} className="flex items-center justify-between text-sm">
                        <span className="flex min-w-0 items-center gap-2.5 pr-3 text-slate-700">
                          <FoodThumb name={l.food_name} className="h-8 w-8 rounded-xl text-base" />
                          <span className="truncate">{l.food_name}</span>
                        </span>
                        <span className="shrink-0 font-semibold text-slate-500">{num(l.calories)} kcal</span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
};

export default DashboardPage;
