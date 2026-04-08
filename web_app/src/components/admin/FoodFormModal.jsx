import { useState, useEffect } from 'react';
import { X, Plus, Minus } from 'lucide-react';

const foodCategories = ['Trái cây', 'Rau củ', 'Thịt', 'Hải sản', 'Đồ uống', 'Thực phẩm chức năng', 'Ngũ cốc', 'Sữa và các sản phẩm từ sữa'];

const defaultFood = {
  name: '',
  category: '',
  status: 'pending',
  servingSize: '',
  servingUnit: 'g',
  calories: 0,
  protein: 0,
  carbs: 0,
  fat: 0,
  fiber: 0,
};

const FoodFormModal = ({ isOpen, onClose, onSubmit, initialData }) => {
  const [formData, setFormData] = useState(defaultFood);
  const [servings, setServings] = useState([
    { name: 'Nhỏ', multiplier: 0.5 },
    { name: 'Vừa', multiplier: 1 },
    { name: 'Lớn', multiplier: 1.5 },
  ]);

  const isEdit = Boolean(initialData?.id);

  useEffect(() => {
    if (initialData) {
      setFormData({
        ...initialData,
        servingUnit: initialData.servingUnit || 'g',
      });
    } else {
      setFormData(defaultFood);
    }
  }, [initialData, isOpen]);

  const handleChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const handleServingChange = (index, field, value) => {
    setServings((prev) => {
      const updated = [...prev];
      updated[index] = { ...updated[index], [field]: value };
      return updated;
    });
  };

  const addServing = () => {
    setServings((prev) => [...prev, { name: '', multiplier: 1 }]);
  };

  const removeServing = (index) => {
    setServings((prev) => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit({ ...formData, servings });
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-slate-900/60 px-4 py-10">
      <div className="relative w-full max-w-4xl rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl">
        <button
          type="button"
          aria-label="Đóng"
          onClick={onClose}
          className="absolute right-4 top-4 rounded-full border border-slate-200 bg-white p-2 text-slate-600 transition hover:border-slate-300 hover:text-slate-900"
        >
          <X className="h-4 w-4" />
        </button>

        <h2 className="mb-6 text-lg font-semibold text-slate-800">
          {isEdit ? 'Chỉnh sửa thực phẩm' : 'Thêm mới thực phẩm'}
        </h2>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="grid gap-6 md:grid-cols-2">
            <div className="space-y-4 rounded-2xl border border-slate-100 bg-slate-50/80 p-5">
              <h3 className="text-sm font-semibold text-slate-700">Thông tin cơ bản</h3>
              
              <div>
                <label className="mb-1.5 block text-xs font-medium text-slate-600">
                  Tên thực phẩm <span className="text-rose-500">*</span>
                </label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => handleChange('name', e.target.value)}
                  placeholder="Nhập tên thực phẩm"
                  required
                  className="w-full rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                />
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-medium text-slate-600">
                  Danh mục <span className="text-rose-500">*</span>
                </label>
                <select
                  value={formData.category}
                  onChange={(e) => handleChange('category', e.target.value)}
                  required
                  className="w-full rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                >
                  <option value="">Chọn danh mục</option>
                  {foodCategories.map((cat) => (
                    <option key={cat} value={cat}>{cat}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-medium text-slate-600">
                  Trạng thái duyệt
                </label>
                <div className="flex gap-3">
                  {['pending', 'approved'].map((status) => (
                    <button
                      key={status}
                      type="button"
                      onClick={() => handleChange('status', status)}
                      className={`flex-1 rounded-xl border px-4 py-2.5 text-sm font-medium transition ${
                        formData.status === status
                          ? 'border-emerald-500 bg-emerald-50 text-emerald-600'
                          : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'
                      }`}
                    >
                      {status === 'approved' ? 'Đã duyệt' : 'Chờ duyệt'}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="space-y-4 rounded-2xl border border-slate-100 bg-slate-50/80 p-5">
              <h3 className="text-sm font-semibold text-slate-700">Thông tin dinh dưỡng (mỗi 100g)</h3>
              
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">Calories</label>
                  <div className="relative">
                    <input
                      type="number"
                      min="0"
                      value={formData.calories}
                      onChange={(e) => handleChange('calories', Number(e.target.value))}
                      className="w-full rounded-xl border border-slate-200 bg-white px-4 py-2.5 pr-12 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                    />
                    <span className="absolute right-4 top-1/2 -translate-y-1/2 text-xs text-slate-400">kcal</span>
                  </div>
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">Protein</label>
                  <div className="relative">
                    <input
                      type="number"
                      min="0"
                      step="0.1"
                      value={formData.protein}
                      onChange={(e) => handleChange('protein', Number(e.target.value))}
                      className="w-full rounded-xl border border-slate-200 bg-white px-4 py-2.5 pr-10 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                    />
                    <span className="absolute right-4 top-1/2 -translate-y-1/2 text-xs text-slate-400">g</span>
                  </div>
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">Carbs</label>
                  <div className="relative">
                    <input
                      type="number"
                      min="0"
                      step="0.1"
                      value={formData.carbs}
                      onChange={(e) => handleChange('carbs', Number(e.target.value))}
                      className="w-full rounded-xl border border-slate-200 bg-white px-4 py-2.5 pr-10 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                    />
                    <span className="absolute right-4 top-1/2 -translate-y-1/2 text-xs text-slate-400">g</span>
                  </div>
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">Fat</label>
                  <div className="relative">
                    <input
                      type="number"
                      min="0"
                      step="0.1"
                      value={formData.fat}
                      onChange={(e) => handleChange('fat', Number(e.target.value))}
                      className="w-full rounded-xl border border-slate-200 bg-white px-4 py-2.5 pr-10 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                    />
                    <span className="absolute right-4 top-1/2 -translate-y-1/2 text-xs text-slate-400">g</span>
                  </div>
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">Chất xơ</label>
                  <div className="relative">
                    <input
                      type="number"
                      min="0"
                      step="0.1"
                      value={formData.fiber}
                      onChange={(e) => handleChange('fiber', Number(e.target.value))}
                      className="w-full rounded-xl border border-slate-200 bg-white px-4 py-2.5 pr-10 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                    />
                    <span className="absolute right-4 top-1/2 -translate-y-1/2 text-xs text-slate-400">g</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-5">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-slate-700">Định nghĩa Serving Size</h3>
              <button
                type="button"
                onClick={addServing}
                className="flex items-center gap-1 rounded-lg border border-emerald-200 px-3 py-1.5 text-xs font-medium text-emerald-600 transition hover:bg-emerald-50"
              >
                <Plus className="h-3 w-3" />
                Thêm
              </button>
            </div>

            <div className="space-y-3">
              <div className="grid gap-3 text-xs font-medium text-slate-500 sm:grid-cols-4">
                <span className="sm:col-span-1">Tên serving</span>
                <span className="sm:col-span-2">Hệ số (so với 100g)</span>
                <span className="sm:col-span-1"></span>
              </div>
              {servings.map((serving, index) => (
                <div key={index} className="grid gap-3 sm:grid-cols-4">
                  <input
                    type="text"
                    value={serving.name}
                    onChange={(e) => handleServingChange(index, 'name', e.target.value)}
                    placeholder="Ví dụ: 1 bát, 1 muỗng..."
                    className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100 sm:col-span-1"
                  />
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    value={serving.multiplier}
                    onChange={(e) => handleServingChange(index, 'multiplier', Number(e.target.value))}
                    className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100 sm:col-span-2"
                  />
                  <button
                    type="button"
                    onClick={() => removeServing(index)}
                    className="flex items-center justify-center rounded-xl border border-slate-200 p-2 text-slate-400 transition hover:border-rose-200 hover:text-rose-500 sm:col-span-1"
                  >
                    <Minus className="h-4 w-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="flex justify-end gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl border border-slate-200 bg-white px-5 py-2.5 text-sm font-medium text-slate-600 transition hover:border-slate-300"
            >
              Hủy
            </button>
            <button
              type="submit"
              className="rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-600"
            >
              {isEdit ? 'Lưu thay đổi' : 'Thêm mới'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default FoodFormModal;