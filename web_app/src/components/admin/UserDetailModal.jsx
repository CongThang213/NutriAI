import { Calendar, Clock, Flame, X, TrendingUp } from 'lucide-react';
import StatusBadge from './StatusBadge';

const formatWeightChange = (value) => `${value > 0 ? '+' : ''}${value} kg`;

const UserDetailModal = ({ user, isOpen, onClose }) => {
  if (!isOpen || !user) return null;

  const initials = user.name
    .split(' ')
    .map((segment) => segment[0])
    .slice(0, 2)
    .join('');

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-slate-900/60 px-4 py-10">
      <div className="relative w-full max-w-3xl rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl">
        <button
          type="button"
          aria-label="Đóng"
          onClick={onClose}
          className="absolute right-4 top-4 rounded-full border border-slate-200 bg-white p-2 text-slate-600 transition hover:border-slate-300 hover:text-slate-900"
        >
          <X className="h-4 w-4" />
        </button>

        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div className="flex items-center gap-4">
            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-emerald-50 text-2xl font-semibold text-emerald-600">
              {initials}
            </div>
            <div>
              <p className="text-lg font-semibold text-slate-800">{user.name}</p>
              <p className="text-sm text-slate-500">{user.email}</p>
            </div>
          </div>
          <StatusBadge status={user.status} className="self-start md:self-auto" />
        </div>

        <div className="mt-4 flex flex-wrap gap-4 text-xs text-slate-500">
          <span className="flex items-center gap-1">
            <Calendar className="h-3.5 w-3.5" />
            Tham gia {user.joinedAt}
          </span>
          <span className="flex items-center gap-1">
            <Clock className="h-3.5 w-3.5" />
            Hoạt động {user.lastActive}
          </span>
          <span className="flex items-center gap-1">
            <Flame className="h-3.5 w-3.5" />
            Daily Cal {user.dailyCal} kcal
          </span>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-3">
          <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-4 text-center">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Logs</p>
            <p className="text-2xl font-semibold text-slate-800">{user.logs.toLocaleString()}</p>
            <p className="text-xs text-slate-400">tổng hoạt động</p>
          </div>
          <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-4 text-center">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Streak</p>
            <p className="text-2xl font-semibold text-slate-800">{user.streak}</p>
            <p className="text-xs text-slate-400">ngày liên tục</p>
          </div>
          <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-4 text-center">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Thay đổi cân nặng</p>
            <p className="text-2xl font-semibold text-slate-800">{formatWeightChange(user.weightChange)}</p>
            <p className="text-xs text-slate-400">tính từ khi bắt đầu</p>
          </div>
        </div>

        <div className="mt-6 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <p className="text-sm font-semibold text-slate-700">Mục tiêu</p>
            <span className="text-xs font-medium uppercase tracking-[0.3em] text-slate-400">
              {user.goalType}
            </span>
          </div>
          <p className="mt-1 text-2xl font-semibold text-slate-900">{user.goal}</p>
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-3 text-sm text-slate-600">
              <p className="text-xs uppercase text-slate-400">Mục tiêu cân nặng</p>
              <p className="text-lg font-semibold text-slate-800">{user.targetWeight} kg</p>
            </div>
            <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-3 text-sm text-slate-600">
              <p className="text-xs uppercase text-slate-400">Daily Cal</p>
              <p className="text-lg font-semibold text-slate-800">{user.dailyCal} kcal</p>
            </div>
          </div>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-2">
          <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-4">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Hoạt động gần nhất</p>
            <div className="mt-2 flex items-center justify-between text-sm text-slate-700">
              <span>{user.lastActivityHeadline}</span>
              <TrendingUp className="h-4 w-4 text-slate-400" />
            </div>
          </div>
          <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-4">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Kế hoạch hiện tại</p>
            <div className="mt-2 text-sm text-slate-700">
              <p className="font-semibold text-slate-900">{user.planName}</p>
              <p className="text-xs text-slate-500">{user.planDetail}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default UserDetailModal;