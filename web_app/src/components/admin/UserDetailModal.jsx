import { Calendar, Clock, X } from 'lucide-react';
import StatusBadge from './StatusBadge';

const fmt = (v) => (v ? new Date(v).toLocaleString('vi-VN') : '—');
const val = (v, unit = '') => (v === null || v === undefined || v === '' ? '—' : `${v}${unit}`);

const Stat = ({ label, value }) => (
  <div className="rounded-2xl border border-slate-100 bg-slate-50/80 p-3 text-sm">
    <p className="text-xs uppercase text-slate-400">{label}</p>
    <p className="text-lg font-semibold text-slate-800">{value}</p>
  </div>
);

const UserDetailModal = ({ user, isOpen, onClose }) => {
  if (!isOpen || !user) return null;
  const { profile, active_goal: goal } = user;
  const name = user.full_name || user.email;

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-slate-900/60 px-4 py-10">
      <div className="relative w-full max-w-2xl rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl">
        <button
          type="button"
          aria-label="Đóng"
          onClick={onClose}
          className="absolute right-4 top-4 rounded-full border border-slate-200 bg-white p-2 text-slate-600 hover:text-slate-900"
        >
          <X className="h-4 w-4" />
        </button>

        <div className="flex items-center gap-4">
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-50 text-xl font-semibold text-emerald-600">
            {name.slice(0, 2).toUpperCase()}
          </div>
          <div>
            <p className="text-lg font-semibold text-slate-800">{name}</p>
            <p className="text-sm text-slate-500">{user.email}</p>
          </div>
          <StatusBadge status={user.is_active ? 'active' : 'inactive'} className="ml-auto mr-10" />
        </div>

        <div className="mt-4 flex flex-wrap gap-4 text-xs text-slate-500">
          <span className="flex items-center gap-1"><Calendar className="h-3.5 w-3.5" />Tham gia {fmt(user.created_at)}</span>
          <span className="flex items-center gap-1"><Clock className="h-3.5 w-3.5" />Đăng nhập gần nhất {fmt(user.last_login)}</span>
        </div>

        <h3 className="mt-6 mb-2 text-sm font-semibold text-slate-700">Hồ sơ</h3>
        {profile ? (
          <div className="grid gap-3 sm:grid-cols-3">
            <Stat label="Giới tính" value={val(profile.gender)} />
            <Stat label="Tuổi" value={val(profile.age)} />
            <Stat label="Chiều cao" value={val(profile.height_cm, ' cm')} />
            <Stat label="BMI" value={val(profile.bmi)} />
            <Stat label="Phân loại BMI" value={val(profile.bmi_category)} />
            <Stat label="Mức vận động" value={val(profile.activity_level)} />
          </div>
        ) : (
          <p className="text-sm text-slate-400">Người dùng chưa tạo hồ sơ.</p>
        )}

        <h3 className="mt-6 mb-2 text-sm font-semibold text-slate-700">Mục tiêu đang áp dụng</h3>
        {goal ? (
          <div className="grid gap-3 sm:grid-cols-3">
            <Stat label="Loại mục tiêu" value={val(goal.goal_type)} />
            <Stat label="Cân nặng hiện tại" value={val(goal.current_weight_kg, ' kg')} />
            <Stat label="Cân nặng mục tiêu" value={val(goal.target_weight_kg, ' kg')} />
            <Stat label="Calo / ngày" value={val(goal.daily_calorie_target, ' kcal')} />
            <Stat label="Protein" value={val(goal.protein_target_g, ' g')} />
            <Stat label="Carbs / Fat" value={`${val(goal.carbs_target_g)} / ${val(goal.fat_target_g)} g`} />
          </div>
        ) : (
          <p className="text-sm text-slate-400">Chưa đặt mục tiêu.</p>
        )}
      </div>
    </div>
  );
};

export default UserDetailModal;
