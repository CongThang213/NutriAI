import { useCallback, useEffect, useState } from 'react';
import { Plus, Search } from 'lucide-react';
import DataTable from '../../components/admin/DataTable';
import FoodFormModal from '../../components/admin/FoodFormModal';
import Pager from '../../components/admin/Pager';
import StatusBadge from '../../components/admin/StatusBadge';
import { createAdminFoodApi, deleteAdminFoodApi, listAdminFoodsApi, updateAdminFoodApi } from '../../api/adminApi';
import { getApiErrorMessage } from '../../api/httpClient';

const PAGE_SIZE = 20;

const FoodsPage = () => {
  const [search, setSearch] = useState('');
  const [query, setQuery] = useState('');
  const [skip, setSkip] = useState(0);
  const [data, setData] = useState({ foods: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState('');
  const [editing, setEditing] = useState(null);

  useEffect(() => {
    const t = setTimeout(() => {
      setQuery(search.trim());
      setSkip(0);
    }, 350);
    return () => clearTimeout(t);
  }, [search]);

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      setData(await listAdminFoodsApi({ skip, limit: PAGE_SIZE, search: query }));
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không tải được danh sách thực phẩm.'));
    } finally {
      setLoading(false);
    }
  }, [skip, query]);

  useEffect(() => {
    load();
  }, [load]);

  const handleSave = async (payload) => {
    setSubmitting(true);
    setFormError('');
    try {
      if (editing) await updateAdminFoodApi(editing.food_id, payload);
      else await createAdminFoodApi(payload);
      setModalOpen(false);
      setEditing(null);
      load();
    } catch (e) {
      setFormError(getApiErrorMessage(e, editing ? 'Không cập nhật được thực phẩm.' : 'Không tạo được thực phẩm.'));
    } finally {
      setSubmitting(false);
    }
  };

  const openForm = (food) => {
    setEditing(food);
    setFormError('');
    setModalOpen(true);
  };

  const remove = async (food) => {
    if (!window.confirm(`Xóa "${food.name_vi}"? Thực phẩm sẽ bị ẩn khỏi ứng dụng.`)) return;
    try {
      await deleteAdminFoodApi(food.food_id);
      load();
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không xóa được thực phẩm.'));
    }
  };

  const btn = 'rounded-full border px-3 py-1.5 text-xs font-semibold transition';
  const columns = [
    {
      key: 'name_vi',
      header: 'Thực phẩm',
      render: (_, row) => (
        <div>
          <p className="font-medium text-slate-800">{row.name_vi}</p>
          {row.name_en && <p className="text-xs text-slate-500">{row.name_en}</p>}
        </div>
      ),
    },
    { key: 'category', header: 'Danh mục' },
    { key: 'calories_per_100g', header: 'kcal/100g', render: (v) => Math.round(v) },
    {
      key: 'macros',
      header: 'P / C / F (g)',
      render: (_, r) => `${r.protein_per_100g} / ${r.carbs_per_100g} / ${r.fat_per_100g}`,
    },
    {
      key: 'is_verified',
      header: 'Trạng thái',
      render: (v) => <StatusBadge status={v ? 'approved' : 'pending'} />,
    },
    {
      key: 'actions',
      header: '',
      render: (_, row) => (
        <div className="flex gap-2">
          <button type="button" onClick={() => openForm(row)} className={`${btn} border-emerald-200 text-emerald-600 hover:bg-emerald-50`}>
            Sửa
          </button>
          <button type="button" onClick={() => remove(row)} className={`${btn} border-rose-200 text-rose-600 hover:bg-rose-50`}>
            Xóa
          </button>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-800">Danh mục thực phẩm</h1>
          <p className="text-sm text-slate-500">{data.total} thực phẩm</p>
        </div>
        <button
          type="button"
          onClick={() => openForm(null)}
          className="flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-white hover:bg-emerald-600"
        >
          <Plus className="h-4 w-4" /> Thêm thực phẩm
        </button>
      </div>

      <div className="relative max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <input
          type="text"
          placeholder="Tìm thực phẩm..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full rounded-xl border border-slate-200 py-2.5 pl-10 pr-4 text-sm focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
        />
      </div>

      {error && <p className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-600">{error}</p>}

      <DataTable columns={columns} data={data.foods.map((f) => ({ ...f, id: f.food_id }))} loading={loading} />
      <Pager skip={skip} limit={PAGE_SIZE} total={data.total} onChange={setSkip} />

      <FoodFormModal
        isOpen={modalOpen}
        initial={editing}
        onClose={() => {
          setModalOpen(false);
          setEditing(null);
        }}
        onSubmit={handleSave}
        submitting={submitting}
        error={formError}
      />
    </div>
  );
};

export default FoodsPage;
