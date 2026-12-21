import type { LucideIcon } from 'lucide-react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

interface StatCardProps {
  title: string;
  value: string | number;
  change?: string;
  changeType?: 'positive' | 'negative' | 'neutral';
  icon: LucideIcon;
  className?: string;
}

const StatCard = ({ title, value, change, changeType = 'neutral', icon: Icon, className }: StatCardProps) => {
  const changeColors = {
    positive: 'text-emerald-600 bg-emerald-50',
    negative: 'text-rose-600 bg-rose-50',
    neutral: 'text-slate-600 bg-slate-100',
  };

  return (
    <div className={twMerge('rounded-2xl border border-slate-100 bg-white p-5 shadow-sm', className)}>
      <div className="mb-3 flex items-center justify-between">
        <span className="text-sm font-medium text-slate-500">{title}</span>
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-slate-100">
          <Icon className="h-5 w-5 text-slate-600" />
        </div>
      </div>
      <div className="flex items-end justify-between">
        <p className="text-2xl font-bold text-slate-800">{value}</p>
        {change && (
          <span
            className={clsx(
              'flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold',
              changeColors[changeType]
            )}
          >
            {change}
          </span>
        )}
      </div>
    </div>
  );
};

export default StatCard;