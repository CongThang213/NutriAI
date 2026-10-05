import React from 'react';
import { Edit2, Trash2, Clock, StickyNote, Flame } from 'lucide-react';

const FoodLogItem = ({ item, onEdit, onDelete }) => {
  const calories = Number(item.calories || 0);
  const protein = Number(item.protein_g || 0);
  const carbs = Number(item.carbs_g || 0);
  const fat = Number(item.fat_g || 0);
  const servingSize = Number(item.serving_size_g || 0);
  const quantity = Number(item.quantity || 1);

  // Format time (e.g. "12:30:00" -> "12:30")
  const formatTime = (timeStr) => {
    if (!timeStr) return null;
    const parts = timeStr.split(':');
    if (parts.length >= 2) {
      return `${parts[0]}:${parts[1]}`;
    }
    return timeStr;
  };

  return (
    <div className="group p-4 bg-[#0b1116] border border-gray-800/80 hover:border-gray-700 rounded-2xl transition-all duration-200 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      {/* Left: Food Name, Serving Size, Time & Notes */}
      <div className="space-y-1.5 flex-1 min-w-0">
        <div className="flex items-center gap-2 flex-wrap">
          <h4 className="font-semibold text-white text-sm sm:text-base tracking-tight truncate">
            {item.food_name}
          </h4>

          {item.meal_time && (
            <span className="inline-flex items-center gap-1 text-[11px] text-gray-400 bg-gray-800/60 px-2 py-0.5 rounded-md">
              <Clock size={11} className="text-gray-400" />
              <span>{formatTime(item.meal_time)}</span>
            </span>
          )}

          {item.was_ai_recognized && (
            <span className="text-[10px] font-semibold text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-2 py-0.5 rounded-full">
              AI Vision
            </span>
          )}
        </div>

        {/* Portion and multiplier */}
        <p className="text-xs text-gray-400">
          <span className="text-gray-300 font-medium">{servingSize}g</span>
          {quantity !== 1 && (
            <span className="text-gray-500"> × {quantity} (tổng {(servingSize * quantity).toFixed(0)}g)</span>
          )}
        </p>

        {/* User notes if present */}
        {item.notes && (
          <div className="flex items-start gap-1.5 text-xs text-gray-400/90 italic pt-0.5">
            <StickyNote size={12} className="text-gray-500 mt-0.5 flex-shrink-0" />
            <span className="line-clamp-2">{item.notes}</span>
          </div>
        )}
      </div>

      {/* Right: Nutrition metrics and Action buttons */}
      <div className="flex items-center justify-between sm:justify-end gap-4 pt-2 sm:pt-0 border-t sm:border-t-0 border-gray-800/60">
        {/* Macros */}
        <div className="flex items-center gap-3 text-right">
          <div>
            <div className="flex items-center gap-1 text-white font-bold text-sm sm:text-base">
              <Flame size={15} className="text-emerald-400 flex-shrink-0" />
              <span>{calories.toFixed(0)}</span>
              <span className="text-[11px] font-normal text-gray-400">kcal</span>
            </div>
            <div className="flex items-center gap-2 text-[11px] text-gray-400 font-medium">
              <span title="Chất đạm"><span className="text-emerald-400 font-semibold">P</span> {protein.toFixed(1)}g</span>
              <span className="text-gray-600">•</span>
              <span title="Tinh bột"><span className="text-blue-400 font-semibold">C</span> {carbs.toFixed(1)}g</span>
              <span className="text-gray-600">•</span>
              <span title="Chất béo"><span className="text-purple-400 font-semibold">F</span> {fat.toFixed(1)}g</span>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center gap-1 sm:opacity-90 group-hover:opacity-100 transition-opacity">
          <button
            type="button"
            onClick={() => onEdit(item)}
            className="p-2 rounded-xl text-gray-400 hover:text-white hover:bg-gray-800 active:scale-95 transition-colors"
            title="Chỉnh sửa món ăn"
            aria-label={`Edit ${item.food_name}`}
          >
            <Edit2 size={15} />
          </button>
          <button
            type="button"
            onClick={() => onDelete(item)}
            className="p-2 rounded-xl text-gray-400 hover:text-red-400 hover:bg-red-500/10 active:scale-95 transition-colors"
            title="Xóa món ăn"
            aria-label={`Delete ${item.food_name}`}
          >
            <Trash2 size={15} />
          </button>
        </div>
      </div>
    </div>
  );
};

export default FoodLogItem;
