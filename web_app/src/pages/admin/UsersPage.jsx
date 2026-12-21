import { useCallback, useEffect, useState } from 'react';
import { Search } from 'lucide-react';
import DataTable from '../../components/admin/DataTable';
import Pager from '../../components/admin/Pager';
import StatusBadge from '../../components/admin/StatusBadge';
import UserDetailModal from '../../components/admin/UserDetailModal';
import { getApiErrorMessage } from '../../api/httpClient';
import {
  deleteAdminUserApi,
  getAdminUserApi,
  listAdminUsersApi,
  updateAdminUserStatusApi,
} from '../../api/adminApi';
import { useAuth } from '../../contexts/useAuth';

const PAGE_SIZE = 20;

const formatDate = (value) => (value ? new Date(value).toLocaleDateString('vi-VN') : '—');

const UsersPage = () => {
  const { user: me } = useAuth();
  const [search, setSearch] = useState('');
  const [query, setQuery] = useState('');
  const [skip, setSkip] = useState(0);
  const [data, setData] = useState({ users: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedUser, setSelectedUser] = useState(null);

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
      setData(await listAdminUsersApi({ skip, limit: PAGE_SIZE, search: query }));
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không tải được danh sách người dùng.'));
    } finally {
      setLoading(false);
    }
  }, [skip, query]);

  useEffect(() => {
    load();
  }, [load]);

  const openDetail = async (row) => {
    try {
      setSelectedUser(await getAdminUserApi(row.user_id));
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không tải được chi tiết người dùng.'));
    }
  };

  const toggleActive = async (row) => {
    try {
      await updateAdminUserStatusApi(row.user_id, { is_active: !row.is_active });
      load();
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không cập nhật được trạng thái.'));
    }
  };

  const toggleAdmin = async (row) => {
    const grant = !row.is_admin;
    if (!window.confirm(`${grant ? 'Cấp quyền admin cho' : 'Thu hồi quyền admin của'} ${row.email}?`)) return;
    try {
      await updateAdminUserStatusApi(row.user_id, { is_admin: grant });
      load();
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không cập nhật được quyền.'));
    }
  };

  const remove = async (row) => {
    if (!window.confirm(`Xóa vĩnh viễn ${row.email}? Toàn bộ dữ liệu của người dùng sẽ mất.`)) return;
    try {
      await deleteAdminUserApi(row.user_id);
      load();
    } catch (e) {
      setError(getApiErrorMessage(e, 'Không xóa được người dùng.'));
    }
  };

  const btn = 'rounded-full border px-3 py-1.5 text-xs font-semibold transition';
  const columns = [
    {
      key: 'email',
      header: 'Người dùng',
      render: (_, row) => (
        <div>
          <p className="font-medium text-slate-800">{row.full_name || '(chưa đặt tên)'}</p>
          <p className="text-xs text-slate-500">{row.email}</p>
        </div>
      ),
    },
    { key: 'created_at', header: 'Tham gia', render: formatDate },
    { key: 'last_login', header: 'Đăng nhập gần nhất', render: formatDate },
    {
      key: 'is_active',
      header: 'Trạng thái',
      render: (_, row) => (
        <div className="flex gap-1.5">
          <StatusBadge status={row.is_active ? 'active' : 'inactive'} />
          {row.is_admin && <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-medium text-indigo-600">Admin</span>}
        </div>
      ),
    },
    {
      key: 'actions',
      header: '',
      render: (_, row) => {
        const isSelf = row.user_id === me?.id;
        return (
          <div className="flex gap-2">
            <button type="button" onClick={() => openDetail(row)} className={`${btn} border-emerald-200 text-emerald-600 hover:bg-emerald-50`}>
              Xem
            </button>
            <button type="button" disabled={isSelf} onClick={() => toggleActive(row)} className={`${btn} border-slate-200 text-slate-600 hover:bg-slate-100 disabled:opacity-40`}>
              {row.is_active ? 'Khóa' : 'Mở khóa'}
            </button>
            <button type="button" disabled={isSelf} onClick={() => toggleAdmin(row)} className={`${btn} border-indigo-200 text-indigo-600 hover:bg-indigo-50 disabled:opacity-40`}>
              {row.is_admin ? 'Thu hồi admin' : 'Cấp admin'}
            </button>
            <button type="button" disabled={isSelf} onClick={() => remove(row)} className={`${btn} border-rose-200 text-rose-600 hover:bg-rose-50 disabled:opacity-40`}>
              Xóa
            </button>
          </div>
        );
      },
    },
  ];

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-bold text-slate-800">Quản lý người dùng</h1>
        <p className="text-sm text-slate-500">{data.total} người dùng trong hệ thống</p>
      </div>

      <div className="relative max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <input
          type="text"
          placeholder="Tìm theo tên hoặc email..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full rounded-xl border border-slate-200 py-2.5 pl-10 pr-4 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
        />
      </div>

      {error && <p className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-600">{error}</p>}

      <DataTable columns={columns} data={data.users} loading={loading} />
      <Pager skip={skip} limit={PAGE_SIZE} total={data.total} onChange={setSkip} />

      <UserDetailModal user={selectedUser} isOpen={Boolean(selectedUser)} onClose={() => setSelectedUser(null)} />
    </div>
  );
};

export default UsersPage;
