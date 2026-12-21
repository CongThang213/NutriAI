import { useEffect, useRef, useState } from 'react';
import { Lightbulb, Plus, Trash2, X } from 'lucide-react';
import { listAdminFoodsApi } from '../../api/adminApi';
import { listRecipeCategoriesApi } from '../../api/recipeApi';

const input =
  'w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100';

const emptyIngredient = () => ({ key: Math.random().toString(36).slice(2), name: '', food_id: null, quantity: '', unit: 'gram' });

const emptyForm = () => ({
  name_vi: '',
  name_en: '',
  category: '',
  servings: '2',
  prep_time_minutes: '',
  cook_time_minutes: '',
  difficulty_level: 'easy',
  description: '',
  steps: '',
  tags: '',
  ingredients: [emptyIngredient(), emptyIngredient()],
});

const stepText = (s) => (typeof s === 'string' ? s : s?.description || s?.text || s?.instruction || '');

// Chuyển chi tiết công thức từ API thành state của form (chế độ sửa)
const toForm = (r) => ({
  name_vi: r.name_vi ?? '',
  name_en: r.name_en ?? '',
  category: r.category ?? '',
  servings: String(r.servings ?? '2'),
  prep_time_minutes: r.prep_time_minutes == null ? '' : String(r.prep_time_minutes),
  cook_time_minutes: r.cook_time_minutes == null ? '' : String(r.cook_time_minutes),
  difficulty_level: r.difficulty_level || 'easy',
  description: r.description ?? '',
  steps: (r.instructions_steps || []).map(stepText).filter(Boolean).join('\n'),
  tags: (r.tags || []).join(', '),
  ingredients: (r.ingredients?.length ? r.ingredients : [{}]).map((i) => ({
    key: Math.random().toString(36).slice(2),
    name: i.ingredient_name ?? '',
    food_id: i.food_id ?? null,
    quantity: i.quantity == null ? '' : String(Number(i.quantity)),
    unit: i.unit === 'ml' ? 'ml' : 'gram',
  })),
});

const EXAMPLE = {
  name_vi: 'Salad ức gà',
  name_en: 'Chicken breast salad',
  category: 'Salad',
  servings: '2',
  prep_time_minutes: '10',
  cook_time_minutes: '15',
  difficulty_level: 'easy',
  description: 'Món salad ít calo, giàu protein, phù hợp bữa trưa khi giảm cân.',
  steps: 'Luộc ức gà 15 phút rồi để nguội, xé hoặc thái lát\nRửa sạch xà lách, cà chua; cắt vừa ăn\nTrộn tất cả với dầu ô liu, muối, tiêu',
  tags: 'giảm cân, high-protein, ăn nhanh',
};
const EXAMPLE_INGREDIENTS = [
  { search: 'ức gà', quantity: '300' },
  { search: 'xà lách', quantity: '150' },
  { search: 'cà chua', quantity: '100' },
];

const Field = ({ label, required, hint, children }) => (
  <label className="block text-sm font-medium text-slate-700">
    {label} {required && <span className="text-rose-500">*</span>}
    <div className="mt-1">{children}</div>
    {hint && <span className="mt-1 block text-xs font-normal text-slate-400">{hint}</span>}
  </label>
);

// Ô nguyên liệu: gõ để tìm thực phẩm và chọn từ gợi ý để liên kết (tự tính dinh dưỡng).
const IngredientName = ({ value, linked, onText, onPick }) => {
  const [results, setResults] = useState([]);
  const [open, setOpen] = useState(false);
  const timer = useRef(null);

  const handleChange = (e) => {
    const text = e.target.value;
    onText(text);
    clearTimeout(timer.current);
    if (text.trim().length < 2) {
      setResults([]);
      return;
    }
    timer.current = setTimeout(async () => {
      try {
        const data = await listAdminFoodsApi({ search: text.trim(), limit: 6 });
        setResults(data.foods || []);
        setOpen(true);
      } catch {
        setResults([]);
      }
    }, 300);
  };

  return (
    <div className="relative">
      <input
        className={`${input} ${linked ? 'border-emerald-300 bg-emerald-50/40' : ''}`}
        placeholder="Gõ tên, ví dụ: ức gà"
        value={value}
        onChange={handleChange}
        onFocus={() => results.length && setOpen(true)}
        onBlur={() => setTimeout(() => setOpen(false), 150)}
      />
      {open && results.length > 0 && (
        <ul className="absolute z-10 mt-1 max-h-48 w-full overflow-auto rounded-xl border border-slate-200 bg-white shadow-lg">
          {results.map((f) => (
            <li key={f.food_id}>
              <button
                type="button"
                onMouseDown={(e) => e.preventDefault()}
                onClick={() => {
                  onPick(f);
                  setOpen(false);
                }}
                className="flex w-full items-center justify-between px-3 py-2 text-left text-sm hover:bg-emerald-50"
              >
                <span>{f.name_vi}</span>
                <span className="text-xs text-slate-400">{Math.round(f.calories_per_100g)} kcal/100g</span>
              </button>
            </li>
          ))}
        </ul>
      )}
      {linked && <span className="mt-0.5 block text-[11px] text-emerald-600">✓ Đã liên kết thực phẩm</span>}
    </div>
  );
};

const RecipeForm = ({ onClose, onSubmit, submitting, error, initial }) => {
  const editing = Boolean(initial);
  const [form, setForm] = useState(() => (initial ? toForm(initial) : emptyForm()));
  const [categories, setCategories] = useState([]);
  const [localError, setLocalError] = useState('');

  useEffect(() => {
    if (categories.length) return;
    listRecipeCategoriesApi().then(setCategories).catch(() => {});
  }, [categories.length]);

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));
  const setIng = (key, patch) =>
    setForm((f) => ({ ...f, ingredients: f.ingredients.map((i) => (i.key === key ? { ...i, ...patch } : i)) }));

  const fillExample = async () => {
    const ingredients = await Promise.all(
      EXAMPLE_INGREDIENTS.map(async ({ search, quantity }) => {
        try {
          const data = await listAdminFoodsApi({ search, limit: 1 });
          const hit = data.foods?.[0];
          return { ...emptyIngredient(), name: hit?.name_vi || search, food_id: hit?.food_id || null, quantity, unit: 'gram' };
        } catch {
          return { ...emptyIngredient(), name: search, quantity, unit: 'gram' };
        }
      })
    );
    setForm({ ...emptyForm(), ...EXAMPLE, ingredients });
  };

  const close = () => {
    setForm(emptyForm());
    setLocalError('');
    onClose();
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setLocalError('');
    const ingredients = form.ingredients
      .filter((i) => i.name.trim())
      .map((i, idx) => ({
        ingredient_name: i.name.trim(),
        quantity: Number(i.quantity),
        unit: i.unit,
        order_index: idx,
        ...(i.food_id ? { food_id: i.food_id } : {}),
      }));
    if (ingredients.length === 0) return setLocalError('Cần ít nhất 1 nguyên liệu.');
    if (ingredients.some((i) => !(i.quantity > 0))) return setLocalError('Mỗi nguyên liệu cần số lượng lớn hơn 0.');

    const steps = form.steps.split('\n').map((s) => s.trim()).filter(Boolean);
    const optInt = (v) => (v === '' ? null : Number(v));
    onSubmit({
      name_vi: form.name_vi.trim(),
      name_en: form.name_en.trim() || null,
      category: form.category.trim(),
      servings: Number(form.servings),
      prep_time_minutes: optInt(form.prep_time_minutes),
      cook_time_minutes: optInt(form.cook_time_minutes),
      difficulty_level: form.difficulty_level,
      description: form.description.trim() || null,
      instructions: steps.map((s, i) => `${i + 1}. ${s}`).join('\n') || null,
      instructions_steps: steps.length ? steps : null,
      tags: form.tags.split(',').map((t) => t.trim()).filter(Boolean),
      ...(editing ? {} : { is_public: true }),
      ingredients,
    });
  };

  const hasLinked = form.ingredients.some((i) => i.food_id);

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-slate-900/60 px-4 py-10">
      <form onSubmit={handleSubmit} className="relative w-full max-w-3xl space-y-4 rounded-2xl bg-white p-6 shadow-2xl">
        <button type="button" aria-label="Đóng" onClick={close} className="absolute right-4 top-4 rounded-full border border-slate-200 p-2 text-slate-600">
          <X className="h-4 w-4" />
        </button>
        <h2 className="text-lg font-semibold text-slate-800">{editing ? 'Sửa công thức' : 'Thêm công thức'}</h2>

        {!editing && (
        <div className="rounded-xl bg-emerald-50 p-3 text-sm text-emerald-900">
          <p className="flex items-center gap-2 font-semibold">
            <Lightbulb className="h-4 w-4" /> Hướng dẫn nhanh
          </p>
          <ul className="mt-1 list-disc space-y-1 pl-5 text-xs">
            <li>Công thức là <b>một món hoàn chỉnh</b> gồm nhiều nguyên liệu (ví dụ: Salad ức gà). Nguyên liệu đơn lẻ thì thêm ở mục Food Catalog.</li>
            <li><b>Dinh dưỡng được tự tính</b> từ các nguyên liệu đã liên kết: gõ tên rồi <b>chọn từ danh sách gợi ý</b> (ô chuyển xanh). Nguyên liệu không liên kết vẫn lưu nhưng không được tính calo.</li>
            <li>Số lượng tính theo <b>gram</b> cho <b>cả món</b>. Calo mỗi khẩu phần = tổng calo chia cho số khẩu phần.</li>
            <li>Mỗi dòng ở ô “Các bước” là một bước nấu.</li>
          </ul>
          <button type="button" onClick={fillExample} className="mt-2 rounded-lg border border-emerald-300 bg-white px-3 py-1 text-xs font-semibold text-emerald-700 hover:bg-emerald-100">
            Điền ví dụ mẫu (Salad ức gà)
          </button>
        </div>
        )}

        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Tên tiếng Việt" required hint="Ví dụ: Salad ức gà">
            <input required minLength={2} maxLength={255} className={input} placeholder="Salad ức gà" value={form.name_vi} onChange={set('name_vi')} />
          </Field>
          <Field label="Tên tiếng Anh" hint="Không bắt buộc">
            <input maxLength={255} className={input} placeholder="Chicken breast salad" value={form.name_en} onChange={set('name_en')} />
          </Field>
          <Field label="Danh mục" required hint="Chọn từ gợi ý hoặc nhập mới (Salad, Soup, Snack...)">
            <input required minLength={2} list="recipe-categories" className={input} placeholder="Salad" value={form.category} onChange={set('category')} />
            <datalist id="recipe-categories">
              {categories.map((c) => <option key={c} value={c} />)}
            </datalist>
          </Field>
          <Field label="Độ khó">
            <select className={input} value={form.difficulty_level} onChange={set('difficulty_level')}>
              <option value="easy">Dễ</option>
              <option value="medium">Trung bình</option>
              <option value="hard">Khó</option>
            </select>
          </Field>
          <Field label="Số khẩu phần" required hint="Món này đủ cho mấy người ăn">
            <input required type="number" min="1" step="1" className={input} value={form.servings} onChange={set('servings')} />
          </Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Sơ chế (phút)">
              <input type="number" min="0" className={input} placeholder="10" value={form.prep_time_minutes} onChange={set('prep_time_minutes')} />
            </Field>
            <Field label="Nấu (phút)">
              <input type="number" min="0" className={input} placeholder="15" value={form.cook_time_minutes} onChange={set('cook_time_minutes')} />
            </Field>
          </div>
        </div>

        <Field label="Mô tả ngắn">
          <input className={input} placeholder="Món ít calo, giàu protein, hợp bữa trưa" value={form.description} onChange={set('description')} />
        </Field>

        <div>
          <p className="mb-2 text-sm font-medium text-slate-700">Nguyên liệu <span className="text-rose-500">*</span></p>
          <div className="space-y-2">
            {form.ingredients.map((ing) => (
              <div key={ing.key} className="grid grid-cols-[1fr_110px_90px_36px] items-start gap-2">
                <IngredientName
                  value={ing.name}
                  linked={Boolean(ing.food_id)}
                  onText={(text) => setIng(ing.key, { name: text, food_id: null })}
                  onPick={(f) => setIng(ing.key, { name: f.name_vi, food_id: f.food_id })}
                />
                <input type="number" min="0" step="any" className={input} placeholder="Số lượng" value={ing.quantity} onChange={(e) => setIng(ing.key, { quantity: e.target.value })} />
                <select className={input} value={ing.unit} onChange={(e) => setIng(ing.key, { unit: e.target.value })}>
                  <option value="gram">gram</option>
                  <option value="ml">ml</option>
                </select>
                <button
                  type="button"
                  aria-label="Xóa nguyên liệu"
                  disabled={form.ingredients.length <= 1}
                  onClick={() => setForm((f) => ({ ...f, ingredients: f.ingredients.filter((i) => i.key !== ing.key) }))}
                  className="mt-1 rounded-lg p-2 text-slate-400 hover:bg-rose-50 hover:text-rose-500 disabled:opacity-30"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
          <button type="button" onClick={() => setForm((f) => ({ ...f, ingredients: [...f.ingredients, emptyIngredient()] }))} className="mt-2 flex items-center gap-1 text-sm font-medium text-emerald-600 hover:text-emerald-700">
            <Plus className="h-4 w-4" /> Thêm nguyên liệu
          </button>
          {!hasLinked && <p className="mt-2 text-xs text-amber-600">Chưa có nguyên liệu nào được liên kết nên công thức sẽ không có thông tin calo.</p>}
        </div>

        <Field label="Các bước thực hiện" hint="Mỗi dòng là một bước">
          <textarea rows={4} className={input} placeholder={'Luộc ức gà 15 phút\nThái lát\nTrộn cùng rau'} value={form.steps} onChange={set('steps')} />
        </Field>
        <Field label="Thẻ (tags)" hint="Cách nhau bằng dấu phẩy, ví dụ: giảm cân, high-protein">
          <input className={input} placeholder="giảm cân, high-protein" value={form.tags} onChange={set('tags')} />
        </Field>

        <p className="text-xs text-slate-400">Công thức mới ở trạng thái “Chờ duyệt”; bấm “Duyệt” trong danh sách để xác minh.</p>
        {(localError || error) && <p className="rounded-xl bg-rose-50 px-3 py-2 text-sm text-rose-600">{localError || error}</p>}

        <div className="flex justify-end gap-2">
          <button type="button" onClick={close} className="rounded-xl border border-slate-200 px-4 py-2 text-sm text-slate-600">Hủy</button>
          <button type="submit" disabled={submitting} className="rounded-xl bg-emerald-500 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-600 disabled:opacity-60">
            {submitting ? 'Đang lưu...' : editing ? 'Lưu thay đổi' : 'Lưu công thức'}
          </button>
        </div>
      </form>
    </div>
  );
};

// Chỉ mount form khi mở -> state khởi tạo lại mỗi lần
const RecipeFormModal = ({ isOpen, initial = null, submitting = false, error = '', ...rest }) =>
  isOpen ? (
    <RecipeForm key={initial?.recipe_id ?? 'new'} initial={initial} submitting={submitting} error={error} {...rest} />
  ) : null;

export default RecipeFormModal;
