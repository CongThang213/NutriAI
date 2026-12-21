import React from 'react';
import { Flame, Target, ArrowUpRight, Coffee, Sun, Moon, Apple } from 'lucide-react';
import { Link } from 'react-router-dom';

const mealMeta = {
  breakfast: { label: 'Sáng', color: 'text-amber-700', bg: 'bg-amber-500', icon: Coffee },
  lunch: { label: 'Trưa', color: 'text-emerald-600', bg: 'bg-emerald-500', icon: Sun },
  dinner: { label: 'Tối', color: 'text-indigo-600', bg: 'bg-indigo-500', icon: Moon },
  snack: { label: 'Phụ', color: 'text-purple-600', bg: 'bg-purple-500', icon: Apple },
};

const DailyNutritionSummary = ({ summary, activeGoal }) => {
  const calories = Number(summary?.total_calories || 0);
  const protein = Number(summary?.total_protein_g || 0);
  const carbs = Number(summary?.total_carbs_g || 0);
  const fat = Number(summary?.total_fat_g || 0);

  const calTarget = activeGoal?.daily_calorie_target ? Number(activeGoal.daily_calorie_target) : null;
  const proteinTarget = activeGoal?.protein_target_g ? Number(activeGoal.protein_target_g) : null;
  const carbsTarget = activeGoal?.carbs_target_g ? Number(activeGoal.carbs_target_g) : null;
  const fatTarget = activeGoal?.fat_target_g ? Number(activeGoal.fat_target_g) : null;

  const calPercent = calTarget ? Math.min(100, Math.round((calories / calTarget) * 100)) : 0;
  const calRemaining = calTarget ? calTarget - calories : null;

  const mealsBreakdown = summary?.meals_breakdown || {};
  const totalMealCalories = Object.values(mealsBreakdown).reduce((sum, v) => sum + Number(v || 0), 0);

  return (
    <div className="bg-white border border-slate-200/90 rounded-3xl p-5 sm:p-6 shadow-xl space-y-6">
      {/* Top Header: Title and Goal status */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-200">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center text-emerald-600">
            <Flame size={20} />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-800 tracking-tight">Tổng kết dinh dưỡng ngày</h2>
            <p className="text-xs text-slate-500">Số liệu chuẩn xác từ nhật ký khẩu phần</p>
          </div>
        </div>

        {activeGoal ? (
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-cream border border-slate-200 text-xs self-start sm:self-auto">
            <Target size={14} className="text-emerald-600" />
            <span className="text-slate-500">Mục tiêu:</span>
            <span className="font-semibold text-slate-800">{calTarget.toLocaleString()} kcal</span>
          </div>
        ) : (
          <Link
            to="/goals"
            className="inline-flex items-center gap-1.5 text-xs text-emerald-600 hover:text-emerald-600 font-medium px-3 py-1.5 rounded-xl bg-emerald-500/10 border border-emerald-500/20 hover:border-emerald-500/40 transition-colors self-start sm:self-auto"
          >
            <span>Thiết lập mục tiêu cá nhân</span>
            <ArrowUpRight size={13} />
          </Link>
        )}
      </div>

      {/* Main 4-Column Metric Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {/* 1. Calories Card */}
        <div className="col-span-2 sm:col-span-1 p-4 rounded-2xl bg-cream border border-slate-200/80 space-y-3">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span className="font-medium">Năng lượng</span>
            <span className="text-[11px] text-emerald-600 font-semibold">{calTarget ? `${calPercent}%` : 'Đã nạp'}</span>
          </div>
          <div>
            <div className="flex items-baseline gap-1.5">
              <span className="text-2xl sm:text-3xl font-extrabold text-slate-800 tracking-tight">
                {Math.round(calories).toLocaleString('vi-VN')}
              </span>
              <span className="text-xs font-semibold text-slate-500">kcal</span>
            </div>
            {calTarget && (
              <p className="text-[11px] text-slate-500 mt-1">
                {calRemaining >= 0
                  ? `Còn lại ${Math.round(calRemaining).toLocaleString()} kcal`
                  : `Vượt mức ${Math.abs(Math.round(calRemaining)).toLocaleString()} kcal`}
              </p>
            )}
          </div>
          {calTarget && (
            <div className="w-full h-2 rounded-full bg-slate-100 overflow-hidden">
              <div
                className={`h-full transition-all duration-500 ${
                  calPercent > 100 ? 'bg-amber-400' : 'bg-emerald-500'
                }`}
                style={{ width: `${Math.min(100, calPercent)}%` }}
              />
            </div>
          )}
        </div>

        {/* 2. Protein Card */}
        <div className="p-4 rounded-2xl bg-cream border border-slate-200/80 space-y-3">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span className="font-medium text-blue-600">Chất đạm (Protein)</span>
            {proteinTarget && (
              <span className="text-[11px] text-slate-500 font-medium">
                {Math.round((protein / proteinTarget) * 100)}%
              </span>
            )}
          </div>
          <div>
            <div className="flex items-baseline gap-1.5">
              <span className="text-xl sm:text-2xl font-bold text-slate-800 tracking-tight">
                {protein.toFixed(1)}
              </span>
              <span className="text-xs text-slate-500">/ {proteinTarget ? `${proteinTarget}g` : 'g'}</span>
            </div>
          </div>
          {proteinTarget && (
            <div className="w-full h-1.5 rounded-full bg-slate-100 overflow-hidden">
              <div
                className="h-full bg-blue-500 transition-all duration-500"
                style={{ width: `${Math.min(100, (protein / proteinTarget) * 100)}%` }}
              />
            </div>
          )}
        </div>

        {/* 3. Carbs Card */}
        <div className="p-4 rounded-2xl bg-cream border border-slate-200/80 space-y-3">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span className="font-medium text-amber-600">Tinh bột (Carbs)</span>
            {carbsTarget && (
              <span className="text-[11px] text-slate-500 font-medium">
                {Math.round((carbs / carbsTarget) * 100)}%
              </span>
            )}
          </div>
          <div>
            <div className="flex items-baseline gap-1.5">
              <span className="text-xl sm:text-2xl font-bold text-slate-800 tracking-tight">
                {carbs.toFixed(1)}
              </span>
              <span className="text-xs text-slate-500">/ {carbsTarget ? `${carbsTarget}g` : 'g'}</span>
            </div>
          </div>
          {carbsTarget && (
            <div className="w-full h-1.5 rounded-full bg-slate-100 overflow-hidden">
              <div
                className="h-full bg-amber-400 transition-all duration-500"
                style={{ width: `${Math.min(100, (carbs / carbsTarget) * 100)}%` }}
              />
            </div>
          )}
        </div>

        {/* 4. Fat Card */}
        <div className="p-4 rounded-2xl bg-cream border border-slate-200/80 space-y-3">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span className="font-medium text-pink-600">Chất béo (Fat)</span>
            {fatTarget && (
              <span className="text-[11px] text-slate-500 font-medium">
                {Math.round((fat / fatTarget) * 100)}%
              </span>
            )}
          </div>
          <div>
            <div className="flex items-baseline gap-1.5">
              <span className="text-xl sm:text-2xl font-bold text-slate-800 tracking-tight">
                {fat.toFixed(1)}
              </span>
              <span className="text-xs text-slate-500">/ {fatTarget ? `${fatTarget}g` : 'g'}</span>
            </div>
          </div>
          {fatTarget && (
            <div className="w-full h-1.5 rounded-full bg-slate-100 overflow-hidden">
              <div
                className="h-full bg-pink-500 transition-all duration-500"
                style={{ width: `${Math.min(100, (fat / fatTarget) * 100)}%` }}
              />
            </div>
          )}
        </div>
      </div>

      {/* Meals Distribution Strip */}
      {totalMealCalories > 0 && (
        <div className="space-y-2 pt-2 border-t border-slate-200/60">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span className="font-medium">Phân bổ calo theo bữa ăn:</span>
            <div className="flex items-center gap-3">
              {Object.entries(mealMeta).map(([type, meta]) => {
                const cals = Number(mealsBreakdown[type] || 0);
                if (cals <= 0) return null;
                const pct = Math.round((cals / totalMealCalories) * 100);
                return (
                  <span key={type} className={`text-[11px] font-medium ${meta.color}`}>
                    {meta.label}: {pct}% ({cals.toFixed(0)} kcal)
                  </span>
                );
              })}
            </div>
          </div>

          <div className="w-full h-2 rounded-full overflow-hidden bg-slate-100/80 flex">
            {Object.entries(mealMeta).map(([type, meta]) => {
              const cals = Number(mealsBreakdown[type] || 0);
              if (cals <= 0) return null;
              const pct = (cals / totalMealCalories) * 100;
              return (
                <div
                  key={type}
                  className={`${meta.bg} h-full transition-all duration-500`}
                  style={{ width: `${pct}%` }}
                  title={`${meta.label}: ${cals} kcal (${Math.round(pct)}%)`}
                />
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};

export default DailyNutritionSummary;
