import { useState } from 'react';
import { X } from 'lucide-react';

const empty = {
  name_vi: '',
  name_en: '',
  category: '',
  calories_per_100g: '',
  protein_per_100g: '',
  carbs_per_100g: '',
  fat_per_100g: '',
};

const field = 'w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100';

const FoodFormModal = ({ isOpen, onClose, onSubmit, submitting = false, error = '' }) => {
  const [form, setForm] = useState(empty);
  if (!isOpen) return null;

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const handleSubmit = (e) => {
    e.preventDefault();
    const num = (v) => (v === '' ? 0 : Number(v));
    onSubmit({
      name_vi: form.name_vi.trim(),
      name_en: form.name_en.trim() || null,
      category: form.category.trim(),
      calories_per_100g: num(form.calories_per_100g),
      protein_per_100g: num(form.protein_per_100g),
      carbs_per_100g: num(form.carbs_per_100g),
      fat_per_100g: num(form.fat_per_100g),
    });
  };

  const close = () => {
    setForm(empty);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-slate-900/60 px-4 py-10">
      <form onSubmit={handleSubmit} className="relative w-full max-w-lg space-y-4 rounded-2xl bg-white p-6 shadow-2xl">
        <button type="button" aria-label="Đóng" onClick={close} className="absolute right-4 top-4 rounded-full border border-slate-200 p-2 text-slate-600">
          <X className="h-4 w-4" />
        </button>
        <h2 className="text-lg font-semibold text-slate-800">Thêm thực phẩm</h2>

        <label className="block text-sm text-slate-600">Tên tiếng Việt *
          <input required maxLength={255} className={field} value={form.name_vi} onChange={set('name_vi')} />
        </label>
        <label className="block text-sm text-slate-600">Tên tiếng Anh
          <input maxLength={255} className={field} value={form.name_en} onChange={set('name_en')} />
        </label>
        <label className="block text-sm text-slate-600">Danh mục *
          <input required maxLength={100} className={field} value={form.category} onChange={set('category')} />
        </label>

        <p className="text-xs font-medium uppercase text-slate-400">Dinh dưỡng trên 100g</p>
        <div className="grid grid-cols-2 gap-3">
          {[
            ['calories_per_100g', 'Calo (kcal) *', true],
            ['protein_per_100g', 'Protein (g)'],
            ['carbs_per_100g', 'Carbs (g)'],
            ['fat_per_100g', 'Chất béo (g)'],
          ].map(([key, label, required]) => (
            <label key={key} className="block text-sm text-slate-600">{label}
              <input required={required} type="number" min="0" step="0.1" className={field} value={form[key]} onChange={set(key)} />
            </label>
          ))}
        </div>

        <p className="text-xs text-slate-400">Thực phẩm mới ở trạng thái chưa xác minh.</p>
        {error && <p className="rounded-xl bg-rose-50 px-3 py-2 text-sm text-rose-600">{error}</p>}

        <div className="flex justify-end gap-2">
          <button type="button" onClick={close} className="rounded-xl border border-slate-200 px-4 py-2 text-sm text-slate-600">Hủy</button>
          <button type="submit" disabled={submitting} className="rounded-xl bg-emerald-500 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-600 disabled:opacity-60">
            {submitting ? 'Đang lưu...' : 'Lưu'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default FoodFormModal;
