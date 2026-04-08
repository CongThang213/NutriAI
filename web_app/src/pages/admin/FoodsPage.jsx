import { useState, useMemo } from 'react';
import { Search, Filter, MoreVertical, Leaf, AlertCircle, Plus } from 'lucide-react';
import DataTable from '../../components/admin/DataTable';
import FoodFormModal from '../../components/admin/FoodFormModal';

const foodCategories = ['Trái cây', 'Rau củ', 'Thịt', 'Hải sản', 'Đồ uống', 'Thực phẩm chức năng', 'Ngũ cốc', 'Sữa và các sản phẩm từ sữa'];

const mockFoods = [
  {
    id: 1,
    name: 'Gạo lứt huyết rồng',
    category: 'Ngũ cốc',
    calories: 360,
    protein: 7.5,
    carbs: 77,
    fat: 2.9,
    fiber: 4.5,
    servingSize: '100g',
    servingUnit: 'g',
    healthScore: 85,
    status: 'approved',
    isHealthy: true,
    servings: [
      { name: '1 chén nhỏ', multiplier: 0.5 },
      { name: '1 chén vừa', multiplier: 1 },
      { name: '1 chén lớn', multiplier: 1.5 },
    ],
  },
  {
    id: 2,
    name: 'Ức gà',
    category: 'Thịt',
    calories: 165,
    protein: 31,
    carbs: 0,
    fat: 3.6,
    fiber: 0,
    servingSize: '100g',
    servingUnit: 'g',
    healthScore: 92,
    status: 'approved',
    isHealthy: true,
    servings: [
      { name: '1 miếng nhỏ', multiplier: 0.6 },
      { name: '1 miếng vừa', multiplier: 1 },
      { name: '1 đùi', multiplier: 1.8 },
    ],
  },
  {
    id: 3,
    name: 'Bông cải xanh',
    category: 'Rau củ',
    calories: 34,
    protein: 2.8,
    carbs: 6.6,
    fat: 0.4,
    fiber: 2.6,
    servingSize: '100g',
    servingUnit: 'g',
    healthScore: 95,
    status: 'approved',
    isHealthy: true,
    servings: [
      { name: '1 bông nhỏ', multiplier: 0.4 },
      { name: '1 bông vừa', multiplier: 1 },
      { name: '1 đĩa', multiplier: 2 },
    ],
  },
  {
    id: 4,
    name: 'Nước ngọt có gas',
    category: 'Đồ uống',
    calories: 140,
    protein: 0,
    carbs: 39,
    fat: 0,
    fiber: 0,
    servingSize: '100ml',
    servingUnit: 'ml',
    healthScore: 25,
    status: 'approved',
    isHealthy: false,
    servings: [
      { name: 'Lon nhỏ', multiplier: 1.5 },
      { name: 'Lon vừa', multiplier: 2.5 },
      { name: 'Chai lớn', multiplier: 5 },
    ],
  },
  {
    id: 5,
    name: 'Cá hồi',
    category: 'Hải sản',
    calories: 208,
    protein: 20,
    carbs: 0,
    fat: 13,
    fiber: 0,
    servingSize: '100g',
    servingUnit: 'g',
    healthScore: 90,
    status: 'pending',
    isHealthy: true,
    servings: [
      { name: '1 lát', multiplier: 0.5 },
      { name: '1 miếng vừa', multiplier: 1 },
      { name: '1 miếng lớn', multiplier: 1.8 },
    ],
  },
  {
    id: 6,
    name: 'Chuối',
    category: 'Trái cây',
    calories: 89,
    protein: 1.1,
    carbs: 22.8,
    fat: 0.3,
    fiber: 2.6,
    servingSize: '100g',
    servingUnit: 'g',
    healthScore: 88,
    status: 'approved',
    isHealthy: true,
    servings: [
      { name: '1 quả nhỏ', multiplier: 0.7 },
      { name: '1 quả vừa', multiplier: 1 },
      { name: '1 quả lớn', multiplier: 1.5 },
    ],
  },
  {
    id: 7,
    name: 'Khoai tây chiên',
    category: 'Đồ uống',
    calories: 312,
    protein: 3.4,
    carbs: 41,
    fat: 15,
    fiber: 3.8,
    servingSize: '100g',
    servingUnit: 'g',
    healthScore: 30,
    status: 'pending',
    isHealthy: false,
    servings: [
      { name: '1 túi nhỏ', multiplier: 0.8 },
      { name: '1 túi vừa', multiplier: 1.5 },
      { name: '1 túi lớn', multiplier: 2.5 },
    ],
  },
  {
    id: 8,
    name: 'Sữa chua Hy Lạp',
    category: 'Sữa và các sản phẩm từ sữa',
    calories: 97,
    protein: 9,
    carbs: 3.6,
    fat: 5,
    fiber: 0,
    servingSize: '100g',
    servingUnit: 'g',
    healthScore: 82,
    status: 'approved',
    isHealthy: true,
    servings: [
      { name: '1 hộp nhỏ', multiplier: 0.8 },
      { name: '1 hộp vừa', multiplier: 1 },
      { name: '1 hộp lớn', multiplier: 1.5 },
    ],
  },
];

const FoodsPage = () => {
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingFood, setEditingFood] = useState(null);
  const [foods, setFoods] = useState(mockFoods);

  const filteredData = useMemo(() => {
    return foods.filter((food) => {
      const matchSearch = food.name.toLowerCase().includes(search.toLowerCase());
      const matchCategory = !categoryFilter || food.category === categoryFilter;
      return matchSearch && matchCategory;
    });
  }, [foods, search, categoryFilter]);

  const handleAddNew = () => {
    setEditingFood(null);
    setIsModalOpen(true);
  };

  const handleEdit = (food) => {
    setEditingFood(food);
    setIsModalOpen(true);
  };

  const handleSubmit = (formData) => {
    if (editingFood) {
      setFoods((prev) =>
        prev.map((f) => (f.id === editingFood.id ? { ...formData, id: editingFood.id } : f))
      );
    } else {
      setFoods((prev) => [...prev, { ...formData, id: Math.max(...prev.map((f) => f.id)) + 1 }]);
    }
  };

  const columns = [
    {
      key: 'name',
      header: 'Tên thực phẩm',
      render: (_, row) => (
        <div className="flex items-center gap-3">
          <div className={`flex h-10 w-10 items-center justify-center rounded-lg ${row.isHealthy ? 'bg-emerald-100' : 'bg-amber-100'}`}>
            <Leaf className={`h-5 w-5 ${row.isHealthy ? 'text-emerald-600' : 'text-amber-600'}`} />
          </div>
          <div>
            <p className="font-medium text-slate-800">{row.name}</p>
            <p className="text-xs text-slate-500">{row.servingSize}</p>
          </div>
        </div>
      ),
    },
    { key: 'category', header: 'Danh mục' },
    {
      key: 'calories',
      header: 'Calories',
      render: (val, row) => (
        <div className="flex items-center gap-2">
          <span className="font-medium text-slate-800">{val}</span>
          {!row.isHealthy && (
            <AlertCircle className="h-3.5 w-3.5 text-amber-500" />
          )}
        </div>
      ),
    },
    {
      key: 'nutrients',
      header: 'Dinh dưỡng',
      render: (_, row) => (
        <div className="flex gap-3 text-xs text-slate-600">
          <span>P: <b>{row.protein}g</b></span>
          <span>C: <b>{row.carbs}g</b></span>
          <span>F: <b>{row.fat}g</b></span>
        </div>
      ),
    },
    {
      key: 'healthScore',
      header: 'Điểm sức khỏe',
      render: (score) => (
        <div className="flex items-center gap-2">
          <div className="h-2 w-16 overflow-hidden rounded-full bg-slate-100">
            <div
              className={`h-full rounded-full ${score >= 80 ? 'bg-emerald-500' : score >= 60 ? 'bg-amber-500' : 'bg-rose-500'}`}
              style={{ width: `${score}%` }}
            />
          </div>
          <span className="text-sm font-medium text-slate-700">{score}</span>
        </div>
      ),
    },
    {
      key: 'status',
      header: 'Trạng thái',
      render: (status) => (
        <span
          className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium ${
            status === 'approved'
              ? 'bg-emerald-50 text-emerald-600'
              : 'bg-amber-50 text-amber-600'
          }`}
        >
          {status === 'approved' ? 'Đã duyệt' : 'Chờ duyệt'}
        </span>
      ),
    },
    {
      key: 'actions',
      header: '',
      render: (_, row) => (
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => handleEdit(row)}
            className="rounded-full border border-emerald-200 px-4 py-1.5 text-xs font-semibold text-emerald-600 transition hover:border-emerald-300 hover:bg-emerald-50"
          >
            Sửa
          </button>
          <button className="rounded-full border border-slate-200 px-2 py-1.5 text-xs font-medium text-slate-500 transition hover:border-slate-300 hover:bg-slate-100">
            <MoreVertical className="h-4 w-4 text-slate-500" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-800">Danh mục thực phẩm</h1>
          <p className="text-sm text-slate-500">Quản lý thông tin dinh dưỡng các loại thực phẩm</p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={handleAddNew}
            className="flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-600"
          >
            <Plus className="h-4 w-4" />
            Thêm mới
          </button>
          <button className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:border-slate-300">
            <Filter className="h-4 w-4" />
            Lọc
          </button>
        </div>
      </div>

      <div className="flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            placeholder="Tìm thực phẩm..."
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
          <option value="">Tất cả danh mục</option>
          {foodCategories.map((cat) => (
            <option key={cat} value={cat}>{cat}</option>
          ))}
        </select>
      </div>

      <DataTable columns={columns} data={filteredData} pageSize={10} />

      <FoodFormModal
        isOpen={isModalOpen}
        onClose={() => {
          setIsModalOpen(false);
          setEditingFood(null);
        }}
        onSubmit={handleSubmit}
        initialData={editingFood}
      />
    </div>
  );
};

export default FoodsPage;