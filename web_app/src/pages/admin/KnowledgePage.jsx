import { useState } from 'react';
import { Search, Plus, FileText, BookOpen, Lightbulb, Edit3, Trash2, Eye, Tag, Calendar, ChevronRight } from 'lucide-react';
import StatusBadge from '../../components/admin/StatusBadge';
import ArticleEditorModal from '../../components/admin/ArticleEditorModal';

const knowledgeCategories = [
  { id: 'articles', name: 'Bài viết dinh dưỡng', icon: FileText, count: 45 },
  { id: 'facts', name: 'Sự kiện & Tips', icon: Lightbulb, count: 28 },
  { id: 'guides', name: 'Hướng dẫn sức khỏe', icon: BookOpen, count: 15 },
];

const mockArticles = [
  {
    id: 1,
    title: 'Chế độ ăn giảm cân hiệu quả',
    summary: 'Hướng dẫn chi tiết cách giảm cân an toàn và hiệu quả.',
    category: 'articles',
    author: 'BS. Nguyễn Văn A',
    createdAt: '28/01/2026',
    views: 4523,
    status: 'published',
    language: 'vn',
    reliability: 92,
    tags: ['giảm cân', 'dinh dưỡng'],
  },
  {
    id: 2,
    title: 'Vitamin C và hệ miễn dịch',
    summary: 'Tìm hiểu vai trò của Vitamin C trong việc tăng cường miễn dịch.',
    category: 'articles',
    author: 'TS. Trần Thị B',
    createdAt: '27/01/2026',
    views: 3210,
    status: 'published',
    language: 'vn',
    reliability: 88,
    tags: ['vitamin', 'miễn dịch'],
  },
  {
    id: 3,
    title: 'Protein thực vật vs động vật',
    summary: 'So sánh giá trị dinh dưỡng giữa protein thực vật và động vật.',
    category: 'facts',
    author: 'CN. Lê Văn C',
    createdAt: '26/01/2026',
    views: 2890,
    status: 'published',
    language: 'vn',
    reliability: 85,
    tags: ['protein', 'thể hình'],
  },
  {
    id: 4,
    title: 'Breakfast: The Most Important Meal',
    summary: 'Why eating breakfast matters and what to eat.',
    category: 'guides',
    author: 'BS. Nguyễn Văn A',
    createdAt: '25/01/2026',
    views: 1567,
    status: 'draft',
    language: 'en',
    reliability: 78,
    tags: ['bữa sáng', 'sức khỏe'],
  },
  {
    id: 5,
    title: 'Rau xanh tốt cho sức khỏe',
    summary: 'Lợi ích của rau xanh và các loại rau nên ăn.',
    category: 'articles',
    author: 'TS. Trần Thị B',
    createdAt: '24/01/2026',
    views: 3890,
    status: 'published',
    language: 'vn',
    reliability: 90,
    tags: ['rau xanh', 'vitamin'],
  },
  {
    id: 6,
    title: 'Nước và cơ thể con người',
    summary: 'Tầm quan trọng của việc uống đủ nước mỗi ngày.',
    category: 'facts',
    author: 'CN. Lê Văn C',
    createdAt: '23/01/2026',
    views: 2156,
    status: 'pending',
    language: 'vn',
    reliability: 82,
    tags: ['nước', 'hydrat hóa'],
  },
  {
    id: 7,
    title: 'Chất xơ trong dinh dưỡng',
    summary: 'Vai trò của chất xơ với hệ tiêu hóa.',
    category: 'guides',
    author: 'BS. Nguyễn Văn A',
    createdAt: '22/01/2026',
    views: 1789,
    status: 'published',
    language: 'vn',
    reliability: 87,
    tags: ['chất xơ', 'tiêu hóa'],
  },
  {
    id: 8,
    title: 'Chế độ ăn Keto là gì?',
    summary: 'Tìm hiểu về chế độ ăn Keto và hiệu quả giảm cân.',
    category: 'articles',
    author: 'TS. Trần Thị B',
    createdAt: '21/01/2026',
    views: 5670,
    status: 'published',
    language: 'vn',
    reliability: 75,
    tags: ['keto', 'chế độ ăn'],
  },
];

const KnowledgePage = () => {
  const [search, setSearch] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [selectedCategory, setSelectedCategory] = useState(knowledgeCategories[0].id);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingArticle, setEditingArticle] = useState(null);
  const [articles, setArticles] = useState(mockArticles);

  const filteredArticles = articles.filter((article) => {
    const matchSearch = article.title.toLowerCase().includes(search.toLowerCase());
    const matchCategory = !categoryFilter || article.category === categoryFilter;
    return matchSearch && matchCategory;
  }).filter((article) => article.category === selectedCategory || !selectedCategory);

  const getCategoryIcon = (catId) => {
    const cat = knowledgeCategories.find(c => c.id === catId);
    return cat ? cat.icon : FileText;
  };

  const handleAddNew = () => {
    setEditingArticle(null);
    setIsModalOpen(true);
  };

  const handleEdit = (article) => {
    setEditingArticle(article);
    setIsModalOpen(true);
  };

  const handleSubmit = (formData) => {
    if (editingArticle) {
      setArticles((prev) =>
        prev.map((a) => (a.id === editingArticle.id ? { ...formData, id: editingArticle.id } : a))
      );
    } else {
      setArticles((prev) => [
        ...prev,
        { ...formData, id: Math.max(...prev.map((a) => a.id)) + 1 },
      ]);
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-800">Kiến thức dinh dưỡng</h1>
          <p className="text-sm text-slate-500">Quản lý nội dung kiến thức cho AI</p>
        </div>
        <button
          type="button"
          onClick={handleAddNew}
          className="flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-600"
        >
          <Plus className="h-4 w-4" />
          Thêm bài viết
        </button>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-4">
        <div className="space-y-2">
          {knowledgeCategories.map((cat) => {
            const Icon = cat.icon;
            const isActive = selectedCategory === cat.id;
            return (
              <button
                key={cat.id}
                type="button"
                onClick={() => setSelectedCategory(isActive ? '' : cat.id)}
                className={`flex w-full items-center gap-3 rounded-xl p-3 text-left transition ${
                  isActive
                    ? 'bg-emerald-50 border border-emerald-200'
                    : 'bg-white border border-slate-100 hover:border-slate-200'
                }`}
              >
                <div className={`flex h-10 w-10 items-center justify-center rounded-lg ${isActive ? 'bg-emerald-100' : 'bg-slate-100'}`}>
                  <Icon className={`h-5 w-5 ${isActive ? 'text-emerald-600' : 'text-slate-600'}`} />
                </div>
                <div className="flex-1">
                  <p className={`text-sm font-medium ${isActive ? 'text-emerald-700' : 'text-slate-700'}`}>{cat.name}</p>
                  <p className="text-xs text-slate-500">{cat.count} bài viết</p>
                </div>
                <ChevronRight className={`h-4 w-4 text-slate-400 transition ${isActive ? 'rotate-90 text-emerald-500' : ''}`} />
              </button>
            );
          })}
        </div>

        <div className="lg:col-span-3 space-y-4">
          <div className="flex flex-col gap-3 sm:flex-row">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                placeholder="Tìm bài viết..."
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
              <option value="">Tất cả</option>
              {knowledgeCategories.map((cat) => (
                <option key={cat.id} value={cat.id}>{cat.name}</option>
              ))}
            </select>
          </div>

          <div className="space-y-3">
            {filteredArticles.map((article) => {
              const Icon = getCategoryIcon(article.category);
              return (
                <div
                  key={article.id}
                  className="group flex items-center gap-4 rounded-xl border border-slate-100 bg-white p-4 shadow-sm transition hover:border-emerald-200 hover:shadow-md"
                >
                  <div className="hidden flex-shrink-0 sm:flex">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-slate-100">
                      <Icon className="h-6 w-6 text-slate-600" />
                    </div>
                  </div>

                  <div className="flex-1 min-w-0">
                    <h3 className="font-semibold text-slate-800 truncate">{article.title}</h3>
                    <p className="mt-1 text-xs text-slate-500 line-clamp-1">{article.summary}</p>
                    <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-slate-500">
                      <span className="flex items-center gap-1">
                        <Calendar className="h-3.5 w-3.5" />
                        {article.createdAt}
                      </span>
                      <span className="flex items-center gap-1">
                        <Eye className="h-3.5 w-3.5" />
                        {article.views.toLocaleString()} lượt xem
                      </span>
                      {article.language && (
                        <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                          article.language === 'vn' ? 'bg-blue-50 text-blue-600' : 'bg-purple-50 text-purple-600'
                        }`}>
                          {article.language === 'vn' ? 'VN' : 'EN'}
                        </span>
                      )}
                    </div>
                    <div className="mt-2 flex flex-wrap gap-1">
                      {article.tags.map((tag) => (
                        <span key={tag} className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-600">
                          <Tag className="h-2.5 w-2.5" />
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="flex flex-shrink-0 items-center gap-2">
                    <StatusBadge status={article.status} />
                    <div className="flex gap-1 opacity-0 transition group-hover:opacity-100">
                      <button
                        type="button"
                        onClick={() => handleEdit(article)}
                        className="rounded-lg p-2 text-slate-400 hover:bg-slate-100 hover:text-slate-600"
                      >
                        <Edit3 className="h-4 w-4" />
                      </button>
                      <button className="rounded-lg p-2 text-slate-400 hover:bg-slate-100 hover:text-rose-500">
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      <ArticleEditorModal
        isOpen={isModalOpen}
        onClose={() => {
          setIsModalOpen(false);
          setEditingArticle(null);
        }}
        onSubmit={handleSubmit}
        initialData={editingArticle}
      />
    </div>
  );
};

export default KnowledgePage;