import { useState, useEffect, useMemo } from 'react';
import { X, Plus, Minus, ChevronRight, ChevronLeft, Image as ImageIcon, Clock, ChefHat, Flame } from 'lucide-react';

const foodDatabase = [
  { id: 1, name: 'Gạo lứt huyết rồng', calories: 360, protein: 7.5, carbs: 77, fat: 2.9 },
  { id: 2, name: 'Ức gà', calories: 165, protein: 31, carbs: 0, fat: 3.6 },
  { id: 3, name: 'Bông cải xanh', calories: 34, protein: 2.8, carbs: 6.6, fat: 0.4 },
  { id: 4, name: 'Cá hồi', calories: 208, protein: 20, carbs: 0, fat: 13 },
  { id: 5, name: 'Chuối', calories: 89, protein: 1.1, carbs: 22.8, fat: 0.3 },
  { id: 6, name: 'Khoai tây', calories: 77, protein: 2, carbs: 17, fat: 0.1 },
  { id: 7, name: 'Trứng gà', calories: 155, protein: 13, carbs: 1.1, fat: 11 },
  { id: 8, name: 'Thịt bò', calories: 250, protein: 26, carbs: 0, fat: 15 },
  { id: 9, name: 'Cà chua', calories: 18, protein: 0.9, carbs: 3.9, fat: 0.2 },
  { id: 10, name: 'Hành tây', calories: 40, protein: 1.1, carbs: 9.3, fat: 0.1 },
  { id: 11, name: 'Tỏi', calories: 149, protein: 6.4, carbs: 33, fat: 0.5 },
  { id: 12, name: 'Dầu olive', calories: 884, protein: 0, carbs: 0, fat: 100 },
  { id: 13, name: 'Sữa tươi', calories: 61, protein: 3.2, carbs: 4.8, fat: 3.3 },
  { id: 14, name: 'Phô mai', calories: 402, protein: 25, carbs: 1.3, fat: 33 },
  { id: 15, name: 'Mì Ý', calories: 131, protein: 5, carbs: 25, fat: 1.1 },
];

const difficultyOptions = [
  { value: 'easy', label: 'Dễ', color: 'emerald' },
  { value: 'medium', label: 'Trung bình', color: 'amber' },
  { value: 'hard', label: 'Khó', color: 'rose' },
];

const defaultRecipe = {
  name: '',
  description: '',
  image: null,
  prepTime: 30,
  difficulty: 'easy',
  servings: 2,
  category: 'Buổi trưa',
  status: 'draft',
};

const RecipeMultiStepForm = ({ isOpen, onClose, onSubmit, initialData }) => {
  const [currentStep, setCurrentStep] = useState(1);
  const [formData, setFormData] = useState(defaultRecipe);
  const [ingredients, setIngredients] = useState([]);
  const [searchFood, setSearchFood] = useState('');
  const [showFoodDropdown, setShowFoodDropdown] = useState(false);

  const isEdit = Boolean(initialData?.id);

  useEffect(() => {
    if (initialData) {
      setFormData({
        ...initialData,
        difficulty: initialData.difficulty || 'easy',
      });
      setIngredients(initialData.ingredients || []);
    } else {
      setFormData(defaultRecipe);
      setIngredients([]);
    }
    setCurrentStep(1);
  }, [initialData, isOpen]);

  const handleChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const addIngredient = (food) => {
    if (!food) return;
    const newIngredient = {
      id: Date.now(),
      foodId: food.id,
      foodName: food.name,
      weight: 100,
      calories: food.calories,
      protein: food.protein,
      carbs: food.carbs,
      fat: food.fat,
    };
    setIngredients((prev) => [...prev, newIngredient]);
    setSearchFood('');
    setShowFoodDropdown(false);
  };

  const updateIngredient = (id, field, value) => {
    setIngredients((prev) =>
      prev.map((ing) => {
        if (ing.id === id) {
          const updated = { ...ing, [field]: value };
          if (field === 'weight') {
            const ratio = value / 100;
            updated.calories = Math.round(ing.calories * ratio);
            updated.protein = parseFloat((ing.protein * ratio).toFixed(1));
            updated.carbs = parseFloat((ing.carbs * ratio).toFixed(1));
            updated.fat = parseFloat((ing.fat * ratio).toFixed(1));
          }
          return updated;
        }
        return ing;
      })
    );
  };

  const removeIngredient = (id) => {
    setIngredients((prev) => prev.filter((ing) => ing.id !== id));
  };

  const nutritionSummary = useMemo(() => {
    return ingredients.reduce(
      (acc, ing) => ({
        calories: acc.calories + ing.calories,
        protein: acc.protein + ing.protein,
        carbs: acc.carbs + ing.carbs,
        fat: acc.fat + ing.fat,
      }),
      { calories: 0, protein: 0, carbs: 0, fat: 0 }
    );
  }, [ingredients]);

  const filteredFoods = foodDatabase.filter((food) =>
    food.name.toLowerCase().includes(searchFood.toLowerCase())
  );

  const handleSubmit = () => {
    onSubmit({
      ...formData,
      ingredients,
      calories: nutritionSummary.calories,
      protein: nutritionSummary.protein,
      carbs: nutritionSummary.carbs,
      fat: nutritionSummary.fat,
    });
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
          {isEdit ? 'Chỉnh sửa công thức' : 'Tạo công thức mới'}
        </h2>

        <div className="mb-6 flex items-center gap-2">
          <div className="flex flex-1 items-center gap-2">
            <div
              className={`flex h-8 w-8 items-center justify-center rounded-full text-sm font-semibold ${
                currentStep >= 1 ? 'bg-emerald-500 text-white' : 'bg-slate-200 text-slate-500'
              }`}
            >
              1
            </div>
            <span className={`text-sm ${currentStep >= 1 ? 'text-slate-700' : 'text-slate-400'}`}>
              Thông tin cơ bản
            </span>
          </div>
          <div className="h-0.5 w-12 bg-slate-200">
            <div
              className={`h-full bg-emerald-500 transition-all ${currentStep >= 2 ? 'w-full' : 'w-0'}`}
            />
          </div>
          <div className="flex flex-1 items-center gap-2">
            <div
              className={`flex h-8 w-8 items-center justify-center rounded-full text-sm font-semibold ${
                currentStep >= 2 ? 'bg-emerald-500 text-white' : 'bg-slate-200 text-slate-500'
              }`}
            >
              2
            </div>
            <span className={`text-sm ${currentStep >= 2 ? 'text-slate-700' : 'text-slate-400'}`}>
              Nguyên liệu & Dinh dưỡng
            </span>
          </div>
        </div>

        {currentStep === 1 && (
          <div className="space-y-5">
            <div className="grid gap-5 md:grid-cols-2">
              <div className="space-y-4">
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">
                    Tên công thức <span className="text-rose-500">*</span>
                  </label>
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) => handleChange('name', e.target.value)}
                    placeholder="Nhập tên công thức"
                    required
                    className="w-full rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                  />
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">Mô tả</label>
                  <textarea
                    value={formData.description}
                    onChange={(e) => handleChange('description', e.target.value)}
                    placeholder="Mô tả ngắn về công thức..."
                    rows={3}
                    className="w-full rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                  />
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">Danh mục</label>
                  <select
                    value={formData.category}
                    onChange={(e) => handleChange('category', e.target.value)}
                    className="w-full rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                  >
                    <option value="Buổi sáng">Buổi sáng</option>
                    <option value="Buổi trưa">Buổi trưa</option>
                    <option value="Buổi tối">Buổi tối</option>
                    <option value="Tráng miệng">Tráng miệng</option>
                    <option value="Đồ uống">Đồ uống</option>
                  </select>
                </div>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">Hình ảnh</label>
                  <div className="flex h-40 cursor-pointer items-center justify-center rounded-xl border-2 border-dashed border-slate-200 transition hover:border-emerald-400">
                    <div className="text-center">
                      <ImageIcon className="mx-auto mb-2 h-8 w-8 text-slate-400" />
                      <span className="text-xs text-slate-500">Click để tải ảnh lên</span>
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="mb-1.5 block text-xs font-medium text-slate-600">
                      <Clock className="mr-1 inline h-3.5 w-3.5" />
                      Thời gian (phút)
                    </label>
                    <input
                      type="number"
                      min="1"
                      value={formData.prepTime}
                      onChange={(e) => handleChange('prepTime', Number(e.target.value))}
                      className="w-full rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                    />
                  </div>
                  <div>
                    <label className="mb-1.5 block text-xs font-medium text-slate-600">
                      <ChefHat className="mr-1 inline h-3.5 w-3.5" />
                      Khẩu phần
                    </label>
                    <input
                      type="number"
                      min="1"
                      value={formData.servings}
                      onChange={(e) => handleChange('servings', Number(e.target.value))}
                      className="w-full rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                    />
                  </div>
                </div>

                <div>
                  <label className="mb-1.5 block text-xs font-medium text-slate-600">Độ khó</label>
                  <div className="flex gap-2">
                    {difficultyOptions.map((opt) => (
                      <button
                        key={opt.value}
                        type="button"
                        onClick={() => handleChange('difficulty', opt.value)}
                        className={`flex-1 rounded-xl border px-4 py-2.5 text-sm font-medium transition ${
                          formData.difficulty === opt.value
                            ? 'border-emerald-500 bg-emerald-50 text-emerald-600'
                            : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'
                        }`}
                      >
                        {opt.label}
                      </button>
                    ))}
                  </div>
                </div>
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
                type="button"
                onClick={() => setCurrentStep(2)}
                disabled={!formData.name.trim()}
                className="flex items-center gap-2 rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-600 disabled:cursor-not-allowed disabled:opacity-50"
              >
                Tiếp theo
                <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        )}

        {currentStep === 2 && (
          <div className="space-y-5">
            <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-5">
              <div className="mb-4 flex items-center justify-between">
                <h3 className="text-sm font-semibold text-slate-700">Danh sách nguyên liệu</h3>
                <div className="relative">
                  <div className="flex">
                    <input
                      type="text"
                      value={searchFood}
                      onChange={(e) => {
                        setSearchFood(e.target.value);
                        setShowFoodDropdown(true);
                      }}
                      onFocus={() => setShowFoodDropdown(true)}
                      placeholder="Tìm nguyên liệu..."
                      className="w-64 rounded-l-xl border border-slate-200 border-r-0 bg-white px-4 py-2 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none"
                    />
                    <button
                      type="button"
                      onClick={() => {
                        const food = foodDatabase.find(
                          (f) => f.name.toLowerCase() === searchFood.toLowerCase()
                        );
                        if (food) addIngredient(food);
                      }}
                      className="flex items-center gap-1 rounded-r-xl border border-emerald-500 bg-emerald-500 px-4 py-2 text-sm font-medium text-white transition hover:bg-emerald-600"
                    >
                      <Plus className="h-4 w-4" />
                      Thêm
                    </button>
                  </div>
                  {showFoodDropdown && searchFood && (
                    <div className="absolute z-10 mt-1 max-h-48 w-full overflow-auto rounded-xl border border-slate-200 bg-white shadow-lg">
                      {filteredFoods.length > 0 ? (
                        filteredFoods.map((food) => (
                          <button
                            key={food.id}
                            type="button"
                            onClick={() => addIngredient(food)}
                            className="flex w-full items-center justify-between px-4 py-2 text-left text-sm text-slate-700 hover:bg-slate-50"
                          >
                            <span>{food.name}</span>
                            <span className="text-xs text-slate-400">{food.calories} kcal/100g</span>
                          </button>
                        ))
                      ) : (
                        <div className="px-4 py-2 text-sm text-slate-400">Không tìm thấy</div>
                      )}
                    </div>
                  )}
                </div>
              </div>

              {ingredients.length === 0 ? (
                <div className="py-8 text-center text-sm text-slate-400">
                  Chưa có nguyên liệu nào. Hãy thêm nguyên liệu từ cơ sở dữ liệu.
                </div>
              ) : (
                <div className="space-y-2">
                  <div className="grid gap-3 text-xs font-medium text-slate-500 sm:grid-cols-12">
                    <span className="sm:col-span-4">Tên nguyên liệu</span>
                    <span className="sm:col-span-3">Khối lượng (g)</span>
                    <span className="sm:col-span-2">Calories</span>
                    <span className="sm:col-span-2">P/C/F (g)</span>
                    <span className="sm:col-span-1"></span>
                  </div>
                  {ingredients.map((ing) => (
                    <div
                      key={ing.id}
                      className="grid items-center gap-3 rounded-xl border border-slate-200 bg-white p-3 sm:grid-cols-12"
                    >
                      <span className="text-sm font-medium text-slate-700 sm:col-span-4">
                        {ing.foodName}
                      </span>
                      <input
                        type="number"
                        min="1"
                        value={ing.weight}
                        onChange={(e) => updateIngredient(ing.id, 'weight', Number(e.target.value))}
                        className="rounded-xl border border-slate-200 px-3 py-1.5 text-sm text-slate-700 sm:col-span-3"
                      />
                      <span className="text-sm font-medium text-slate-700 sm:col-span-2">
                        {ing.calories}
                      </span>
                      <span className="text-xs text-slate-500 sm:col-span-2">
                        {ing.protein} / {ing.carbs} / {ing.fat}
                      </span>
                      <button
                        type="button"
                        onClick={() => removeIngredient(ing.id)}
                        className="flex items-center justify-center rounded-xl border border-slate-200 p-1.5 text-slate-400 transition hover:border-rose-200 hover:text-rose-500 sm:col-span-1"
                      >
                        <Minus className="h-4 w-4" />
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {ingredients.length > 0 && (
              <div className="rounded-2xl border border-slate-100 bg-gradient-to-r from-emerald-50 to-teal-50 p-5">
                <h3 className="mb-3 text-sm font-semibold text-slate-700">
                  <Flame className="mr-1 inline h-4 w-4 text-emerald-500" />
                  Tổng dinh dưỡng (cho {formData.servings} người)
                </h3>
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
                  <div className="rounded-xl bg-white p-3 text-center">
                    <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Calories</p>
                    <p className="text-xl font-bold text-slate-800">{nutritionSummary.calories}</p>
                    <p className="text-xs text-slate-400">kcal</p>
                  </div>
                  <div className="rounded-xl bg-white p-3 text-center">
                    <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Protein</p>
                    <p className="text-xl font-bold text-slate-800">{nutritionSummary.protein.toFixed(1)}</p>
                    <p className="text-xs text-slate-400">g</p>
                  </div>
                  <div className="rounded-xl bg-white p-3 text-center">
                    <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Carbs</p>
                    <p className="text-xl font-bold text-slate-800">{nutritionSummary.carbs.toFixed(1)}</p>
                    <p className="text-xs text-slate-400">g</p>
                  </div>
                  <div className="rounded-xl bg-white p-3 text-center">
                    <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Fat</p>
                    <p className="text-xl font-bold text-slate-800">{nutritionSummary.fat.toFixed(1)}</p>
                    <p className="text-xs text-slate-400">g</p>
                  </div>
                  <div className="col-span-2 rounded-xl bg-white p-3 text-center sm:col-span-1">
                    <p className="text-xs uppercase tracking-[0.2em] text-slate-400">/người</p>
                    <p className="text-lg font-bold text-slate-800">
                      {Math.round(nutritionSummary.calories / formData.servings)}
                    </p>
                    <p className="text-xs text-slate-400">kcal</p>
                  </div>
                </div>
              </div>
            )}

            <div className="flex justify-between gap-3 pt-2">
              <button
                type="button"
                onClick={() => setCurrentStep(1)}
                className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-5 py-2.5 text-sm font-medium text-slate-600 transition hover:border-slate-300"
              >
                <ChevronLeft className="h-4 w-4" />
                Quay lại
              </button>
              <button
                type="button"
                onClick={handleSubmit}
                className="rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-600"
              >
                {isEdit ? 'Lưu thay đổi' : 'Tạo công thức'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default RecipeMultiStepForm;