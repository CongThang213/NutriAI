import { useState, useEffect } from 'react';
import { X, Plus, Minus, Bold, Italic, Underline, List, ListOrdered, AlignLeft, AlignCenter, AlignRight, Link, Image, Code, Quote, Heading1, Heading2 } from 'lucide-react';

const knowledgeCategories = [
  { id: 'articles', name: 'Bài viết dinh dưỡng' },
  { id: 'facts', name: 'Sự kiện & Tips' },
  { id: 'guides', name: 'Hướng dẫn sức khỏe' },
];

const defaultArticle = {
  title: '',
  summary: '',
  content: '',
  category: 'articles',
  language: 'vn',
  reliability: 70,
  tags: [],
};

const ArticleEditorModal = ({ isOpen, onClose, onSubmit, initialData }) => {
  const [formData, setFormData] = useState(defaultArticle);
  const [tagInput, setTagInput] = useState('');

  const isEdit = Boolean(initialData?.id);

  useEffect(() => {
    if (initialData) {
      setFormData({
        ...initialData,
        language: initialData.language || 'vn',
        reliability: initialData.reliability || 70,
        tags: initialData.tags || [],
      });
    } else {
      setFormData(defaultArticle);
    }
  }, [initialData, isOpen]);

  const handleChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const addTag = () => {
    const tag = tagInput.trim().toLowerCase();
    if (tag && !formData.tags.includes(tag)) {
      setFormData((prev) => ({ ...prev, tags: [...prev.tags, tag] }));
    }
    setTagInput('');
  };

  const removeTag = (tagToRemove) => {
    setFormData((prev) => ({
      ...prev,
      tags: prev.tags.filter((tag) => tag !== tagToRemove),
    }));
  };

  const handleTagKeyDown = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      addTag();
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-slate-900/60 px-4 py-8">
      <div className="relative w-full max-w-5xl rounded-2xl border border-slate-200 bg-white shadow-2xl">
        <div className="flex items-center justify-between border-b border-slate-100 px-6 py-4">
          <h2 className="text-lg font-semibold text-slate-800">
            {isEdit ? 'Chỉnh sửa bài viết' : 'Tạo bài viết mới'}
          </h2>
          <button
            type="button"
            aria-label="Đóng"
            onClick={onClose}
            className="rounded-full border border-slate-200 bg-white p-2 text-slate-600 transition hover:border-slate-300 hover:text-slate-900"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="flex flex-col lg:flex-row">
          <div className="flex-1 space-y-5 p-6">
            <div>
              <input
                type="text"
                value={formData.title}
                onChange={(e) => handleChange('title', e.target.value)}
                placeholder="Tiêu đề bài viết..."
                className="w-full border-0 border-b-2 border-slate-100 bg-transparent px-0 py-3 text-xl font-semibold text-slate-800 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-0"
              />
            </div>

            <div>
              <textarea
                value={formData.summary}
                onChange={(e) => handleChange('summary', e.target.value)}
                placeholder="Tóm tắt nội dung bài viết..."
                rows={3}
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 px-4 py-3 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
              />
            </div>

            <div className="rounded-xl border border-slate-200">
              <div className="flex flex-wrap items-center gap-1 border-b border-slate-200 bg-slate-50/50 px-3 py-2">
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <Bold className="h-4 w-4" />
                </button>
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <Italic className="h-4 w-4" />
                </button>
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <Underline className="h-4 w-4" />
                </button>
                <div className="mx-1 h-5 w-px bg-slate-200" />
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <Heading1 className="h-4 w-4" />
                </button>
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <Heading2 className="h-4 w-4" />
                </button>
                <div className="mx-1 h-5 w-px bg-slate-200" />
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <List className="h-4 w-4" />
                </button>
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <ListOrdered className="h-4 w-4" />
                </button>
                <div className="mx-1 h-5 w-px bg-slate-200" />
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <AlignLeft className="h-4 w-4" />
                </button>
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <AlignCenter className="h-4 w-4" />
                </button>
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <AlignRight className="h-4 w-4" />
                </button>
                <div className="mx-1 h-5 w-px bg-slate-200" />
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <Link className="h-4 w-4" />
                </button>
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <Image className="h-4 w-4" />
                </button>
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <Code className="h-4 w-4" />
                </button>
                <button type="button" className="rounded p-1.5 text-slate-500 hover:bg-slate-200">
                  <Quote className="h-4 w-4" />
                </button>
              </div>

              <div className="min-h-[300px] p-4">
                <textarea
                  value={formData.content}
                  onChange={(e) => handleChange('content', e.target.value)}
                  placeholder="Viết nội dung bài viết tại đây..."
                  className="h-full min-h-[280px] w-full resize-none border-0 bg-transparent text-sm text-slate-700 placeholder:text-slate-400 focus:outline-none"
                />
              </div>
            </div>
          </div>

          <div className="w-full border-t border-slate-100 bg-slate-50/50 p-6 lg:w-80 lg:border-t-0 lg:border-l">
            <div className="space-y-5">
              <div>
                <label className="mb-2 block text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Danh mục
                </label>
                <select
                  value={formData.category}
                  onChange={(e) => handleChange('category', e.target.value)}
                  className="w-full rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                >
                  {knowledgeCategories.map((cat) => (
                    <option key={cat.id} value={cat.id}>
                      {cat.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-2 block text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Ngôn ngữ
                </label>
                <div className="flex rounded-xl border border-slate-200 bg-white p-1">
                  <button
                    type="button"
                    onClick={() => handleChange('language', 'vn')}
                    className={`flex-1 rounded-lg py-2 text-sm font-medium transition ${
                      formData.language === 'vn'
                        ? 'bg-emerald-500 text-white'
                        : 'text-slate-600 hover:bg-slate-50'
                    }`}
                  >
                    Tiếng Việt
                  </button>
                  <button
                    type="button"
                    onClick={() => handleChange('language', 'en')}
                    className={`flex-1 rounded-lg py-2 text-sm font-medium transition ${
                      formData.language === 'en'
                        ? 'bg-emerald-500 text-white'
                        : 'text-slate-600 hover:bg-slate-50'
                    }`}
                  >
                    English
                  </button>
                </div>
              </div>

              <div>
                <label className="mb-2 block text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Độ tin cậy
                </label>
                <div className="rounded-xl border border-slate-200 bg-white p-4">
                  <div className="mb-2 flex items-center justify-between">
                    <span className="text-xs text-slate-500">Độ tin cậy của nội dung</span>
                    <span className="text-sm font-semibold text-slate-800">{formData.reliability}/100</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    value={formData.reliability}
                    onChange={(e) => handleChange('reliability', Number(e.target.value))}
                    className="h-2 w-full cursor-pointer appearance-none rounded-full bg-slate-200 accent-emerald-500"
                  />
                  <div className="mt-2 flex justify-between text-xs text-slate-400">
                    <span>Thấp</span>
                    <span>Cao</span>
                  </div>
                </div>
              </div>

              <div>
                <label className="mb-2 block text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Tags
                </label>
                <div className="rounded-xl border border-slate-200 bg-white p-3">
                  <div className="mb-2 flex flex-wrap gap-1.5">
                    {formData.tags.map((tag) => (
                      <span
                        key={tag}
                        className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-600"
                      >
                        {tag}
                        <button
                          type="button"
                          onClick={() => removeTag(tag)}
                          className="ml-0.5 rounded-full p-0.5 text-emerald-400 hover:bg-emerald-100 hover:text-emerald-600"
                        >
                          <Minus className="h-3 w-3" />
                        </button>
                      </span>
                    ))}
                  </div>
                  <div className="flex gap-2">
                    <input
                      type="text"
                      value={tagInput}
                      onChange={(e) => setTagInput(e.target.value)}
                      onKeyDown={handleTagKeyDown}
                      placeholder="Nhập tag..."
                      className="flex-1 rounded-lg border border-slate-200 px-3 py-1.5 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                    />
                    <button
                      type="button"
                      onClick={addTag}
                      className="rounded-lg border border-slate-200 bg-slate-50 p-1.5 text-slate-500 transition hover:bg-slate-100"
                    >
                      <Plus className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              </div>

              <div className="flex gap-2 pt-2">
                <button
                  type="button"
                  onClick={onClose}
                  className="flex-1 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-600 transition hover:border-slate-300"
                >
                  Hủy
                </button>
                <button
                  type="submit"
                  className="flex-1 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-600"
                >
                  {isEdit ? 'Lưu' : 'Xuất bản'}
                </button>
              </div>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ArticleEditorModal;