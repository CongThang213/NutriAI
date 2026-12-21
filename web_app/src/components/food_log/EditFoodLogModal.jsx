import React, { useState, useEffect } from 'react';
import { X, Check, AlertCircle, Edit2 } from 'lucide-react';
import { updateFoodLogApi } from '../../api/foodLogApi';
import { getApiErrorMessage } from '../../api/httpClient';

const QUANTITY_PRESETS = [0.5, 1, 1.5, 2];

const mealOptions = [
  { value: 'breakfast', label: 'Bữa sáng' },
  { value: 'lunch', label: 'Bữa trưa' },
  { value: 'dinner', label: 'Bữa tối' },
  { value: 'snack', label: 'Bữa phụ' },
];

const EditFoodLogModal = ({ isOpen, onClose, item, onSuccess }) => {
  const [portionGrams, setPortionGrams] = useState(100);
  const [quantity, setQuantity] = useState(1.0);
  const [mealType, setMealType] = useState('breakfast');
  const [mealTime, setMealTime] = useState('');
  const [notes, setNotes] = useState('');

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState('');

  useEffect(() => {
    if (isOpen && item) {
      setPortionGrams(item.serving_size_g || 100);
      setQuantity(item.quantity || 1.0);
      setMealType(item.meal_type || 'breakfast');
      setMealTime(item.meal_time ? item.meal_time.slice(0, 5) : '');
      setNotes(item.notes || '');
      setSubmitError('');
    }
  }, [isOpen, item]);

  if (!isOpen || !item) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (isSubmitting) return;

    const gramsNum = parseFloat(portionGrams);
    const qtyNum = parseFloat(quantity);

    if (isNaN(gramsNum) || gramsNum <= 0) {
      setSubmitError('Khối lượng khẩu phần phải lớn hơn 0g.');
      return;
    }
    if (isNaN(qtyNum) || qtyNum <= 0) {
      setSubmitError('Số lượng phải lớn hơn 0.');
      return;
    }

    setIsSubmitting(true);
    setSubmitError('');

    try {
      const payload = {
        quantity: qtyNum,
        serving_size_g: gramsNum,
        meal_type: mealType,
        meal_time: mealTime ? `${mealTime}:00` : null,
        notes: notes.trim() || null,
      };

      await updateFoodLogApi(item.log_id, payload);
      onClose();
      onSuccess?.();
    } catch (err) {
      setSubmitError(getApiErrorMessage(err, 'Không thể cập nhật món ăn. Vui lòng thử lại.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 !mt-0">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/70 backdrop-blur-sm transition-opacity"
        onClick={onClose}
      />

      {/* Modal Dialog */}
      <div className="relative bg-white border border-slate-200 rounded-3xl w-full max-w-lg shadow-2xl overflow-hidden animate-fadeIn">
        {/* Header */}
        <div className="flex items-center justify-between p-5 border-b border-slate-200">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 flex items-center justify-center">
              <Edit2 size={16} />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-800 tracking-tight">Chỉnh sửa nhật ký</h2>
              <p className="text-xs text-slate-500 truncate max-w-[260px] sm:max-w-xs">{item.food_name}</p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="p-2 rounded-xl text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors"
          >
            <X size={18} />
          </button>
        </div>

        {/* Form Body */}
        <form onSubmit={handleSubmit} className="p-5 space-y-4">
          {submitError && (
            <div className="p-3 bg-red-500/10 border border-red-500/30 rounded-xl text-xs text-red-600 flex items-start gap-2">
              <AlertCircle size={16} className="text-red-600 flex-shrink-0 mt-0.5" />
              <span>{submitError}</span>
            </div>
          )}

          {/* Portion and Quantity */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Khẩu phần (gam)
              </label>
              <input
                type="number"
                min="1"
                max="5000"
                step="1"
                value={portionGrams}
                onChange={(e) => setPortionGrams(e.target.value)}
                required
                className="w-full bg-cream border border-slate-200 focus:border-emerald-500 rounded-xl px-3.5 py-2 text-sm text-slate-800 focus:outline-none transition-colors"
              />
              <p className="text-[10px] text-slate-500 mt-1">Calo sẽ tự động tính lại theo khối lượng</p>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Hệ số số lượng
              </label>
              <div className="flex items-center gap-1.5">
                {QUANTITY_PRESETS.map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => setQuantity(q)}
                    className={`flex-1 py-2 text-xs font-bold rounded-xl transition-all ${
                      quantity === q
                        ? 'bg-emerald-500 text-white shadow-sm'
                        : 'bg-cream text-slate-500 border border-slate-200 hover:text-slate-900'
                    }`}
                  >
                    {q}x
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Meal Type and Time */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Bữa ăn
              </label>
              <select
                value={mealType}
                onChange={(e) => setMealType(e.target.value)}
                className="w-full bg-cream border border-slate-200 focus:border-emerald-500 rounded-xl px-3.5 py-2 text-sm text-slate-800 focus:outline-none transition-colors"
              >
                {mealOptions.map((opt) => (
                  <option key={opt.value} value={opt.value}>
                    {opt.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 mb-1">
                Thời gian ăn (HH:MM)
              </label>
              <input
                type="time"
                value={mealTime}
                onChange={(e) => setMealTime(e.target.value)}
                className="w-full bg-cream border border-slate-200 focus:border-emerald-500 rounded-xl px-3.5 py-2 text-sm text-slate-800 focus:outline-none transition-colors"
              />
            </div>
          </div>

          {/* Notes */}
          <div>
            <label className="block text-xs font-semibold text-slate-600 mb-1">
              Ghi chú
            </label>
            <textarea
              rows="2"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Ghi chú về bữa ăn..."
              className="w-full bg-cream border border-slate-200 focus:border-emerald-500 rounded-xl p-3 text-xs text-slate-800 placeholder-slate-400 focus:outline-none transition-colors resize-none"
            />
          </div>

          {/* Action Buttons */}
          <div className="pt-3 border-t border-slate-200 flex items-center justify-end gap-3">
            <button
              type="button"
              onClick={onClose}
              disabled={isSubmitting}
              className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors"
            >
              Hủy bỏ
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className="flex items-center gap-2 px-5 py-2 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-50 text-white text-xs font-bold rounded-xl transition-all shadow-md shadow-emerald-500/20 active:scale-95"
            >
              {isSubmitting ? (
                <span>Đang lưu...</span>
              ) : (
                <>
                  <Check size={14} />
                  <span>Cập nhật</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default EditFoodLogModal;
