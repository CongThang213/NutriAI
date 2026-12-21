import { useEffect, useState } from 'react';
import { Lightbulb, X } from 'lucide-react';
import { listFoodCategoriesApi } from '../../api/foodApi';

const empty = {
  name_vi: '',
  name_en: '',
  category: '',
  calories_per_100g: '',
  protein_per_100g: '',
  carbs_per_100g: '',
  fat_per_100g: '',
};

// Số liệu tham khảo (USDA, ức gà luộc bỏ da) để admin biết cách điền
const EXAMPLE = {
  name_vi: 'Ức gà luộc',
  name_en: 'Boiled chicken breast',
  category: 'protein',
  calories_per_100g: '165',
  protein_per_100g: '31',
  carbs_per_100g: '0',
  fat_per_100g: '3.6',
};

const input =
  'w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100';

const Field = ({ label, required, hint, children }) => (
  <label className="block text-sm font-medium text-slate-700">
    {label} {required && <span className="text-rose-500">*</span>}
    <div className="mt-1">{children}</div>
    {hint && <span className="mt-1 block text-xs font-normal text-slate-400">{hint}</span>}
  </label>
);

const toForm = (food) => ({
  name_vi: food.name_vi ?? '',
  name_en: food.name_en ?? '',
  category: food.category ?? '',
  calories_per_100g: String(food.calories_per_100g ?? ''),
  protein_per_100g: String(food.protein_per_100g ?? ''),
  carbs_per_100g: String(food.carbs_per_100g ?? ''),
  fat_per_100g: String(food.fat_per_100g ?? ''),
});

// `initial` = thực phẩm cần sửa; không truyền thì là form thêm mới
const FoodForm = ({ onClose, onSubmit, submitting, error, initial }) => {
  const [form, setForm] = useState(initial ? toForm(initial) : empty);
  const [categories, setCategories] = useState([]);

  useEffect(() => {
    if (categories.length) return;
    listFoodCategoriesApi()
      .then((list) => setCategories(Array.isArray(list) ? list : []))
      .catch(() => {});
  }, [categories.length]);

  const editing = Boolean(initial);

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
      <form onSubmit={handleSubmit} className="relative w-full max-w-xl space-y-4 rounded-2xl bg-white p-6 shadow-2xl">
        <button type="button" aria-label="Đóng" onClick={close} className="absolute right-4 top-4 rounded-full border border-slate-200 p-2 text-slate-600">
          <X className="h-4 w-4" />
        </button>
        <h2 className="text-lg font-semibold text-slate-800">{editing ? 'Sửa thực phẩm' : 'Thêm thực phẩm'}</h2>

        {!editing && (
        <div className="rounded-xl bg-emerald-50 p-3 text-sm text-emerald-900">
          <p className="flex items-center gap-2 font-semibold">
            <Lightbulb className="h-4 w-4" /> Hướng dẫn nhanh
          </p>
          <ul className="mt-1 list-disc space-y-1 pl-5 text-xs">
            <li>Mỗi thực phẩm là <b>một nguyên liệu hoặc món đơn lẻ</b> (ví dụ: Ức gà luộc, Gạo trắng, Cà chua). Món có nhiều nguyên liệu thì tạo ở mục <b>Recipes</b>.</li>
            <li>Dinh dưỡng luôn tính <b>trên 100 g</b>. Lấy từ nhãn bao bì (quy về 100 g), Bảng thành phần thực phẩm Việt Nam (Viện Dinh dưỡng) hoặc USDA FoodData Central.</li>
            <li>Chỉ <b>Tên tiếng Việt, Danh mục và Calo</b> là bắt buộc; ô còn lại để trống sẽ lưu là 0.</li>
          </ul>
          <button
            type="button"
            onClick={() => setForm(EXAMPLE)}
            className="mt-2 rounded-lg border border-emerald-300 bg-white px-3 py-1 text-xs font-semibold text-emerald-700 hover:bg-emerald-100"
          >
            Điền ví dụ mẫu (Ức gà luộc)
          </button>
        </div>
        )}

        <Field label="Tên tiếng Việt" required hint="Tên người dùng sẽ tìm kiếm, ví dụ: Ức gà luộc">
          <input required maxLength={255} className={input} placeholder="Ức gà luộc" value={form.name_vi} onChange={set('name_vi')} />
        </Field>
        <Field label="Tên tiếng Anh" hint="Không bắt buộc, giúp tìm kiếm bằng tiếng Anh">
          <input maxLength={255} className={input} placeholder="Boiled chicken breast" value={form.name_en} onChange={set('name_en')} />
        </Field>
        <Field label="Danh mục" required hint="Chọn từ gợi ý để thống nhất với dữ liệu có sẵn (ví dụ: protein, vegetables, fruit, grains, dairy)">
          <input required list="food-categories" maxLength={100} className={input} placeholder="protein" value={form.category} onChange={set('category')} />
          <datalist id="food-categories">
            {categories.map((c) => (
              <option key={c} value={c} />
            ))}
          </datalist>
        </Field>

        <p className="pt-1 text-xs font-semibold uppercase tracking-wide text-slate-400">Dinh dưỡng trên 100 g</p>
        <div className="grid grid-cols-2 gap-3">
          <Field label="Calo (kcal)" required hint="Ví dụ: 165">
            <input required type="number" min="0" step="0.1" className={input} placeholder="165" value={form.calories_per_100g} onChange={set('calories_per_100g')} />
          </Field>
          <Field label="Protein (g)" hint="Ví dụ: 31">
            <input type="number" min="0" step="0.1" className={input} placeholder="31" value={form.protein_per_100g} onChange={set('protein_per_100g')} />
          </Field>
          <Field label="Carbs (g)" hint="Tinh bột + đường. Ví dụ: 0">
            <input type="number" min="0" step="0.1" className={input} placeholder="0" value={form.carbs_per_100g} onChange={set('carbs_per_100g')} />
          </Field>
          <Field label="Chất béo (g)" hint="Ví dụ: 3.6">
            <input type="number" min="0" step="0.1" className={input} placeholder="3.6" value={form.fat_per_100g} onChange={set('fat_per_100g')} />
          </Field>
        </div>

        <p className="text-xs text-slate-400">Thực phẩm do admin tạo được xác minh ngay và có thể tìm thấy trong ứng dụng.</p>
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

// Chỉ mount form khi mở -> state khởi tạo lại mỗi lần (không cần effect đồng bộ)
const FoodFormModal = ({ isOpen, initial = null, submitting = false, error = '', ...rest }) =>
  isOpen ? (
    <FoodForm key={initial?.food_id ?? 'new'} initial={initial} submitting={submitting} error={error} {...rest} />
  ) : null;

export default FoodFormModal;
