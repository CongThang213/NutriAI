import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Plus } from 'lucide-react';
import RecipeFormModal from '../../components/admin/RecipeFormModal';
import DataTable from '../../components/admin/DataTable';
import Pager from '../../components/admin/Pager';
import StatusBadge from '../../components/admin/StatusBadge';
import {
  createAdminRecipeApi,
  deleteAdminRecipeApi,
  getAdminRecipeApi,
  listAdminRecipesApi,
  updateAdminRecipeApi,
  verifyAdminRecipeApi,
} from '../../api/adminApi';
import { getApiErrorMessage } from '../../api/httpClient';

const PAGE_SIZE = 20;

const RecipesPage = () => {
  const [skip, setSkip] = useState(0);
  const [recipes, setRecipes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      setRecipes(await listAdminRecipesApi({ skip, limit: PAGE_SIZE }));
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không tải được danh sách công thức.'));
    } finally {
      setLoading(false);
    }
  }, [skip]);

  useEffect(() => {
    load();
  }, [load]);

  const handleSave = async (payload) => {
    setSubmitting(true);
    setFormError('');
    try {
      if (editing) await updateAdminRecipeApi(editing.recipe_id, payload);
      else await createAdminRecipeApi(payload);
      setModalOpen(false);
      setEditing(null);
      if (!editing) setSkip(0);
      load();
    } catch (e) {
      setFormError(getApiErrorMessage(e, editing ? 'Không cập nhật được công thức.' : 'Không tạo được công thức.'));
    } finally {
      setSubmitting(false);
    }
  };

  const openEdit = async (r) => {
    try {
      setEditing(await getAdminRecipeApi(r.recipe_id));
      setFormError('');
      setModalOpen(true);
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không tải được công thức.'));
    }
  };

  const act = async (fn, message) => {
    try {
      await fn();
      load();
    } catch (e) {
      setError(getApiErrorMessage(e, message));
    }
  };

  const btn = 'rounded-full border px-3 py-1.5 text-xs font-semibold transition';
  const columns = [
    {
      key: 'name_vi',
      header: 'Công thức',
      render: (_, r) => (
        <Link to={`/recipes/${r.recipe_id}`} className="font-medium text-slate-800 hover:text-emerald-600">
          {r.name_vi}
        </Link>
      ),
    },
    { key: 'category', header: 'Danh mục', render: (v) => v || '—' },
    { key: 'calories_per_serving', header: 'kcal/khẩu phần', render: (v) => (v == null ? '—' : Math.round(v)) },
    { key: 'view_count', header: 'Lượt xem' },
    { key: 'is_verified', header: 'Trạng thái', render: (v) => <StatusBadge status={v ? 'approved' : 'pending'} /> },
    {
      key: 'actions',
      header: '',
      render: (_, r) => (
        <div className="flex gap-2">
          {!r.is_verified && (
            <button
              type="button"
              className={`${btn} border-emerald-200 text-emerald-600 hover:bg-emerald-50`}
              onClick={() => act(() => verifyAdminRecipeApi(r.recipe_id), 'Không duyệt được công thức.')}
            >
              Duyệt
            </button>
          )}
          <button type="button" className={`${btn} border-slate-200 text-slate-600 hover:bg-slate-100`} onClick={() => openEdit(r)}>
            Sửa
          </button>
          <button
            type="button"
            className={`${btn} border-rose-200 text-rose-600 hover:bg-rose-50`}
            onClick={() => {
              if (window.confirm('Xóa công thức này?')) {
                act(() => deleteAdminRecipeApi(r.recipe_id), 'Không xóa được công thức.');
              }
            }}
          >
            Xóa
          </button>
        </div>
      ),
    },
  ];

  const hasNext = recipes.length === PAGE_SIZE;

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-800">Công thức nấu ăn</h1>
          <p className="text-sm text-slate-500">Thêm, duyệt hoặc xóa công thức</p>
        </div>
        <button
          type="button"
          onClick={() => {
            setFormError('');
            setModalOpen(true);
          }}
          className="flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-white hover:bg-emerald-600"
        >
          <Plus className="h-4 w-4" /> Thêm công thức
        </button>
      </div>

      {error && <p className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-600">{error}</p>}

      <DataTable columns={columns} data={recipes.map((r) => ({ ...r, id: r.recipe_id }))} loading={loading} />
      {/* API công thức không trả tổng số, nên chỉ có Trước/Sau */}
      <div className="flex justify-end gap-2 text-sm">
        <button className="rounded-lg border border-slate-200 px-3 py-1.5 disabled:opacity-40" disabled={skip === 0} onClick={() => setSkip(Math.max(0, skip - PAGE_SIZE))}>Trước</button>
        <button className="rounded-lg border border-slate-200 px-3 py-1.5 disabled:opacity-40" disabled={!hasNext} onClick={() => setSkip(skip + PAGE_SIZE)}>Sau</button>
      </div>

      <RecipeFormModal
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

export default RecipesPage;
