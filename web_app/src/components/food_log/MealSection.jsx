import React from 'react';
import { Plus, Coffee, Sun, Moon, Apple } from 'lucide-react';
import FoodLogItem from './FoodLogItem';

const mealConfigurations = {
  breakfast: {
    title: 'Bữa sáng',
    icon: Coffee,
    color: 'text-amber-700',
    bg: 'bg-amber-500/10 border-amber-500/20',
    headerBg: 'border-l-4 border-l-amber-500',
  },
  lunch: {
    title: 'Bữa trưa',
    icon: Sun,
    color: 'text-emerald-600',
    bg: 'bg-emerald-500/10 border-emerald-500/20',
    headerBg: 'border-l-4 border-l-emerald-500',
  },
  dinner: {
    title: 'Bữa tối',
    icon: Moon,
    color: 'text-indigo-600',
    bg: 'bg-indigo-500/10 border-indigo-500/20',
    headerBg: 'border-l-4 border-l-indigo-500',
  },
  snack: {
    title: 'Bữa phụ',
    icon: Apple,
    color: 'text-purple-600',
    bg: 'bg-purple-500/10 border-purple-500/20',
    headerBg: 'border-l-4 border-l-purple-500',
  },
};

const MealSection = ({ mealType, items = [], onAddFood, onEditFood, onDeleteFood }) => {
  const config = mealConfigurations[mealType] || mealConfigurations.snack;
  const Icon = config.icon;

  const totalMealCalories = items.reduce((sum, item) => sum + Number(item.calories || 0), 0);

  return (
    <div className={`bg-white border border-slate-200/90 rounded-3xl p-5 sm:p-6 shadow-xl space-y-4 ${config.headerBg}`}>
      {/* Meal Header */}
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className={`w-9 h-9 rounded-xl flex items-center justify-center ${config.bg} ${config.color}`}>
            <Icon size={19} />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-bold text-slate-800 tracking-tight">{config.title}</h3>
              <span className="text-xs text-slate-500 font-medium">({items.length} món)</span>
            </div>
            {totalMealCalories > 0 && (
              <p className="text-xs text-slate-500">
                Tổng: <span className="font-semibold text-slate-800">{totalMealCalories.toFixed(0)} kcal</span>
              </p>
            )}
          </div>
        </div>

        {/* Add Food Button */}
        <button
          type="button"
          onClick={() => onAddFood(mealType)}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-cream border border-slate-200 hover:border-emerald-500/50 text-slate-700 hover:text-slate-900 text-xs font-semibold active:scale-95 transition-all shadow-sm"
          title={`Thêm món vào ${config.title}`}
        >
          <Plus size={14} className="text-emerald-600" />
          <span>Thêm món</span>
        </button>
      </div>

      {/* Items List or Clean Empty State */}
      {items.length > 0 ? (
        <div className="space-y-2.5">
          {items.map((item) => (
            <FoodLogItem
              key={item.log_id}
              item={item}
              onEdit={onEditFood}
              onDelete={onDeleteFood}
            />
          ))}
        </div>
      ) : (
        <div className="py-6 px-4 rounded-2xl border border-dashed border-slate-200 bg-cream/60 flex flex-col items-center justify-center gap-2 text-center">
          <p className="text-xs text-slate-500">Chưa có món ăn nào trong {config.title.toLowerCase()}</p>
          <button
            type="button"
            onClick={() => onAddFood(mealType)}
            className="text-xs font-medium text-emerald-600 hover:text-emerald-600 hover:underline"
          >
            + Bấm để thêm món ăn
          </button>
        </div>
      )}
    </div>
  );
};

export default MealSection;
