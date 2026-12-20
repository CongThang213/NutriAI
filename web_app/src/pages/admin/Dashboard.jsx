import { useEffect, useState } from 'react';
import { Users, UserCheck, ShieldCheck, MailCheck, UserPlus, CalendarDays, CalendarRange } from 'lucide-react';
import StatCard from '../../components/admin/StatCard';
import { getAdminStatsApi } from '../../api/adminApi';
import { getApiErrorMessage } from '../../api/httpClient';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getAdminStatsApi()
      .then(setStats)
      .catch((e) => setError(getApiErrorMessage(e, 'Không tải được thống kê.')));
  }, []);

  const n = (v) => (v ?? 0).toLocaleString('vi-VN');

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-slate-800">Tổng quan hệ thống</h1>
        <p className="text-sm text-slate-500">Số liệu người dùng lấy trực tiếp từ cơ sở dữ liệu</p>
      </div>

      {error && <p className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-600">{error}</p>}
      {!stats && !error && <p className="text-sm text-slate-400">Đang tải...</p>}

      {stats && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <StatCard title="Tổng người dùng" value={n(stats.total_users)} icon={Users} />
          <StatCard title="Đang hoạt động" value={n(stats.active_users)} icon={UserCheck} />
          <StatCard title="Quản trị viên" value={n(stats.admin_users)} icon={ShieldCheck} />
          <StatCard title="Đã xác thực email" value={n(stats.verified_users)} icon={MailCheck} />
          <StatCard title="Mới hôm nay" value={n(stats.new_users_today)} icon={UserPlus} />
          <StatCard title="Mới trong 7 ngày" value={n(stats.new_users_this_week)} icon={CalendarDays} />
          <StatCard title="Mới trong 30 ngày" value={n(stats.new_users_this_month)} icon={CalendarRange} />
        </div>
      )}
    </div>
  );
};

export default Dashboard;
