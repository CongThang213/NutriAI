import React, { useState } from 'react';
import { X, Trash2, AlertTriangle, AlertCircle } from 'lucide-react';
import { deleteFoodLogApi } from '../../api/foodLogApi';
import { getApiErrorMessage } from '../../api/httpClient';

const mealLabels = {
  breakfast: 'bữa sáng',
  lunch: 'bữa trưa',
  dinner: 'bữa tối',
  snack: 'bữa phụ',
};

const DeleteFoodLogModal = ({ isOpen, onClose, item, onSuccess }) => {
  const [isDeleting, setIsDeleting] = useState(false);
  const [deleteError, setDeleteError] = useState('');

  if (!isOpen || !item) return null;

  const handleConfirmDelete = async () => {
    setIsDeleting(true);
    setDeleteError('');

    try {
      await deleteFoodLogApi(item.log_id);
      onClose();
      onSuccess?.();
    } catch (err) {
      setDeleteError(getApiErrorMessage(err, 'Không thể xóa món ăn này. Vui lòng thử lại.'));
    } finally {
      setIsDeleting(false);
    }
  };

  const mealName = mealLabels[item.meal_type] || 'bữa ăn';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 !mt-0">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/70 backdrop-blur-sm transition-opacity"
        onClick={onClose}
      />

      {/* Modal Dialog */}
      <div className="relative bg-white border border-slate-200 rounded-3xl w-full max-w-md shadow-2xl overflow-hidden animate-fadeIn p-6 space-y-5">
        {/* Warning Icon & Header */}
        <div className="flex items-start gap-4">
          <div className="w-11 h-11 rounded-2xl bg-red-500/10 border border-red-500/20 text-red-600 flex items-center justify-center flex-shrink-0">
            <Trash2 size={22} />
          </div>
          <div className="space-y-1">
            <h3 className="text-base font-bold text-slate-800 tracking-tight">Xóa món ăn khỏi nhật ký</h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Bạn có chắc chắn muốn xóa <span className="font-semibold text-slate-700">&ldquo;{item.food_name}&rdquo;</span> khỏi {mealName}?
            </p>
          </div>
        </div>

        {/* Item preview pill */}
        <div className="p-3 rounded-xl bg-cream border border-slate-200/80 text-xs text-slate-500 flex items-center justify-between">
          <span>Khẩu phần: {item.serving_size_g}g {item.quantity !== 1 ? `× ${item.quantity}` : ''}</span>
          <span className="font-semibold text-slate-800">{Number(item.calories || 0).toFixed(0)} kcal</span>
        </div>

        {deleteError && (
          <div className="p-3 bg-red-500/10 border border-red-500/30 rounded-xl text-xs text-red-600 flex items-start gap-2">
            <AlertCircle size={15} className="text-red-600 flex-shrink-0 mt-0.5" />
            <span>{deleteError}</span>
          </div>
        )}

        {/* Actions */}
        <div className="flex items-center justify-end gap-3 pt-2">
          <button
            type="button"
            onClick={onClose}
            disabled={isDeleting}
            className="px-4 py-2 rounded-xl text-xs font-semibold text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors"
          >
            Hủy bỏ
          </button>
          <button
            type="button"
            onClick={handleConfirmDelete}
            disabled={isDeleting}
            className="flex items-center gap-2 px-5 py-2 bg-red-500 hover:bg-red-600 disabled:opacity-50 text-white text-xs font-bold rounded-xl transition-all shadow-md shadow-red-500/20 active:scale-95"
          >
            {isDeleting ? (
              <span>Đang xóa...</span>
            ) : (
              <>
                <Trash2 size={14} />
                <span>Xác nhận xóa</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default DeleteFoodLogModal;
