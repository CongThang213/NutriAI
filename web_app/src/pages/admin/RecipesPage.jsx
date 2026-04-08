import { useState, useMemo } from 'react';
import { Search, Clock, Flame, Users, ChefHat, MoreVertical, Heart, Plus } from 'lucide-react';
import StatusBadge from '../../components/admin/StatusBadge';
import RecipeMultiStepForm from '../../components/admin/RecipeMultiStepForm';

const mockRecipes = [
  {
    id: 1,
    name: 'Salad Rau Mầm Trộn',
    description: 'Salad tươi ngon giàu vitamin',
    category: 'Buổi trưa',
    calories: 180,
    prepTime: 15,
    servings: 2,
    likes: 234,
    image: null,
    status: 'approved',
    difficulty: 'easy',
    ingredients: [
      { id: 1, foodId: 3, foodName: 'Bông cải xanh', weight: 100, calories: 34, protein: 2.8, carbs: 6.6, fat: 0.4 },
      { id: 2, foodId: 5, foodName: 'Chuối', weight: 50, calories: 45, protein: 0.6, carbs: 11.4, fat: 0.2 },
    ],
  },
  {
    id: 2,
    name: 'Soup Gà Xé Phay',
    description: 'Soup nóng hổi bổ dưỡng',
    category: 'Buổi tối',
    calories: 280,
    prepTime: 45,
    servings: 4,
    likes: 189,
    image: null,
    status: 'approved',
    difficulty: 'easy',
    ingredients: [
      { id: 3, foodId: 2, foodName: 'Ức gà', weight: 200, calories: 330, protein: 62, carbs: 0, fat: 7.2 },
    ],
  },
  {
    id: 3,
    name: 'Cơm Gạo Lứt',
    category: 'Buổi trưa',
    calories: 360,
    prepTime: 30,
    servings: 2,
    likes: 156,
    image: null,
    status: 'approved',
    difficulty: 'easy',
    ingredients: [
      { id: 4, foodId: 1, foodName: 'Gạo lứt huyết rồng', weight: 200, calories: 720, protein: 15, carbs: 154, fat: 5.8 },
    ],
  },
  {
    id: 4,
    name: 'Trứng Chiên Rau',
    category: 'Buổi sáng',
    calories: 320,
    prepTime: 20,
    servings: 2,
    likes: 312,
    image: null,
    status: 'pending',
    difficulty: 'medium',
    ingredients: [
      { id: 5, foodId: 7, foodName: 'Trứng gà', weight: 100, calories: 155, protein: 13, carbs: 1.1, fat: 11 },
      { id: 6, foodId: 3, foodName: 'Bông cải xanh', weight: 50, calories: 17, protein: 1.4, carbs: 3.3, fat: 0.2 },
    ],
  },
  {
    id: 5,
    name: 'Cá Hồi Nướng',
    category: 'Buổi tối',
    calories: 420,
    prepTime: 35,
    servings: 2,
    likes: 445,
    image: null,
    status: 'approved',
    difficulty: 'medium',
    ingredients: [
      { id: 7, foodId: 4, foodName: 'Cá hồi', weight: 200, calories: 416, protein: 40, carbs: 0, fat: 26 },
    ],
  },
  {
    id: 6,
    name: 'Thịt Bò Xào',
    category: 'Buổi trưa',
    calories: 380,
    prepTime: 25,
    servings: 3,
    likes: 278,
    image: null,
    status: 'approved',
    difficulty: 'medium',
    ingredients: [
      { id: 8, foodId: 8, foodName: 'Thịt bò', weight: 200, calories: 500, protein: 52, carbs: 0, fat: 30 },
    ],
  },
  {
    id: 7,
    name: 'Chè Đậu Đen',
    category: 'Tráng miệng',
    calories: 240,
    prepTime: 60,
    servings: 4,
    likes: 189,
    image: null,
    status: 'draft',
    difficulty: 'hard',
    ingredients: [],
  },
  {
    id: 8,
    name: 'Nước Ép Cam',
    category: 'Đồ uống',
    calories: 120,
    prepTime: 10,
    servings: 1,
    likes: 456,
    image: null,
    status: 'approved',
    difficulty: 'easy',
    ingredients: [],
  },
  {
    id: 9,
    name: 'Sinh Tố Bơ',
    category: 'Đồ uống',
    calories: 280,
    prepTime: 10,
    servings: 1,
    likes: 367,
    image: null,
    status: 'approved',
    difficulty: 'easy',
    ingredients: [],
  },
  {
    id: 10,
    name: 'Gỏi Gà',
    category: 'Buổi trưa',
    calories: 290,
    prepTime: 30,
    servings: 2,
    likes: 234,
    image: null,
    status: 'pending',
    difficulty: 'medium',
    ingredients: [],
  },
  {
    id: 11,
    name: 'Miến Trộn',
    category: 'Buổi tối',
    calories: 340,
    prepTime: 25,
    servings: 2,
    likes: 198,
    image: null,
    status: 'approved',
    difficulty: 'medium',
    ingredients: [],
  },
  {
    id: 12,
    name: 'Chả Cá Thối',
    category: 'Buổi trưa',
    calories: 310,
    prepTime: 40,
    servings: 3,
    likes: 145,
    image: null,
    status: 'draft',
    difficulty: 'hard',
    ingredients: [],
  },
];

const RecipesPage = () => {
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingRecipe, setEditingRecipe] = useState(null);
  const [recipes, setRecipes] = useState(mockRecipes);

  const filteredRecipes = useMemo(() => {
    return recipes.filter((recipe) => {
      const matchSearch = recipe.name.toLowerCase().includes(search.toLowerCase());
      const matchCategory = !categoryFilter || recipe.category === categoryFilter;
      return matchSearch && matchCategory;
    });
  }, [recipes, search, categoryFilter]);

  const handleAddNew = () => {
    setEditingRecipe(null);
    setIsModalOpen(true);
  };

  const handleEdit = (recipe) => {
    setEditingRecipe(recipe);
    setIsModalOpen(true);
  };

  const handleSubmit = (formData) => {
    if (editingRecipe) {
      setRecipes((prev) =>
        prev.map((r) => (r.id === editingRecipe.id ? { ...formData, id: editingRecipe.id } : r))
      );
    } else {
      setRecipes((prev) => [
        ...prev,
        { ...formData, id: Math.max(...prev.map((r) => r.id)) + 1 },
      ]);
    }
  };

  const getDifficultyColor = (difficulty) => {
    const colors = {
      easy: 'text-emerald-600 bg-emerald-50',
      medium: 'text-amber-600 bg-amber-50',
      hard: 'text-rose-600 bg-rose-50',
    };
    return colors[difficulty] || colors.easy;
  };

  const getDifficultyLabel = (difficulty) => {
    const labels = { easy: 'Dễ', medium: 'Trung bình', hard: 'Khó' };
    return labels[difficulty] || 'Dễ';
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-800">Công thức nấu ăn</h1>
          <p className="text-sm text-slate-500">Quản lý công thức và thực đơn dinh dưỡng</p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={handleAddNew}
            className="flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-600"
          >
            <Plus className="h-4 w-4" />
            Tạo công thức
          </button>
        </div>
      </div>

      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            placeholder="Tìm công thức..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-xl border border-slate-200 py-2.5 pl-10 pr-4 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
          />
        </div>
        <select
          value={categoryFilter}
          onChange={(e) => setCategoryFilter(e.target.value)}
          className="rounded-xl border border-slate-200 py-2.5 px-4 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
        >
          <option value="">Tất cả bữa</option>
          <option value="Buổi sáng">Buổi sáng</option>
          <option value="Buổi trưa">Buổi trưa</option>
          <option value="Buổi tối">Buổi tối</option>
          <option value="Tráng miệng">Tráng miệng</option>
          <option value="Đồ uống">Đồ uống</option>
        </select>
      </div>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {filteredRecipes.map((recipe) => (
          <div
            key={recipe.id}
            className="group relative flex flex-col rounded-2xl border border-slate-100 bg-white shadow-sm transition hover:border-emerald-200 hover:shadow-md"
          >
            <div className="relative h-36 rounded-t-2xl bg-gradient-to-br from-emerald-100 to-emerald-200 flex items-center justify-center">
              <ChefHat className="h-14 w-14 text-emerald-400" />
              <button className="absolute top-3 right-3 rounded-full bg-white/80 p-1.5 text-rose-500 opacity-0 transition hover:bg-white group-hover:opacity-100">
                <Heart className="h-4 w-4 fill-current" />
              </button>
            </div>

            <div className="flex flex-1 flex-col p-4">
              <div className="mb-2 flex items-start justify-between">
                <h3 className="font-semibold text-slate-800 line-clamp-1">{recipe.name}</h3>
                <button
                  type="button"
                  onClick={() => handleEdit(recipe)}
                  className="rounded-full p-1 text-slate-400 opacity-0 transition hover:bg-slate-100 group-hover:opacity-100"
                >
                  <MoreVertical className="h-4 w-4" />
                </button>
              </div>

              <p className="mb-3 text-xs text-slate-500">{recipe.category}</p>

              <div className="mt-auto flex items-center gap-3 text-xs text-slate-600">
                <span className="flex items-center gap-1">
                  <Flame className="h-3.5 w-3.5" />
                  {recipe.calories} kcal
                </span>
                <span className="flex items-center gap-1">
                  <Clock className="h-3.5 w-3.5" />
                  {recipe.prepTime} phút
                </span>
                <span className="flex items-center gap-1">
                  <Users className="h-3.5 w-3.5" />
                  {recipe.servings} người
                </span>
              </div>

              <div className="mt-3 flex items-center justify-between border-t border-slate-100 pt-3">
                <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${getDifficultyColor(recipe.difficulty)}`}>
                  {getDifficultyLabel(recipe.difficulty)}
                </span>
                <StatusBadge status={recipe.status} />
              </div>
            </div>
          </div>
        ))}
      </div>

      <RecipeMultiStepForm
        isOpen={isModalOpen}
        onClose={() => {
          setIsModalOpen(false);
          setEditingRecipe(null);
        }}
        onSubmit={handleSubmit}
        initialData={editingRecipe}
      />
    </div>
  );
};

export default RecipesPage;