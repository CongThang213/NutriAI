import { twMerge } from 'tailwind-merge';

const statusConfig = {
  active: { label: 'Hoạt động', className: 'bg-emerald-50 text-emerald-600' },
  inactive: { label: 'Không hoạt động', className: 'bg-slate-100 text-slate-500' },
  maintenance: { label: 'Bảo trì', className: 'bg-amber-50 text-amber-600' },
  approved: { label: 'Đã duyệt', className: 'bg-emerald-50 text-emerald-600' },
  pending: { label: 'Chờ duyệt', className: 'bg-amber-50 text-amber-600' },
  rejected: { label: 'Từ chối', className: 'bg-rose-50 text-rose-600' },
  published: { label: 'Đã đăng', className: 'bg-emerald-50 text-emerald-600' },
  draft: { label: 'Nháp', className: 'bg-slate-100 text-slate-500' },
};

export const StatusBadge = ({ status, className }) => {
  const config = statusConfig[status] || { label: status, className: 'bg-slate-100 text-slate-600' };

  return (
    <span
      className={twMerge(
        'inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium',
        config.className,
        className
      )}
    >
      {config.label}
    </span>
  );
};

export default StatusBadge;