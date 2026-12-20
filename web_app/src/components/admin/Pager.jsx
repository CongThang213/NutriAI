import { ChevronLeft, ChevronRight } from 'lucide-react';

const Pager = ({ skip, limit, total, onChange }) => {
  if (!total || total <= limit) return null;
  const page = Math.floor(skip / limit) + 1;
  const pages = Math.ceil(total / limit);
  const btn = 'flex h-8 w-8 items-center justify-center rounded-lg text-slate-600 transition hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-40';
  return (
    <div className="flex items-center justify-between px-1 pt-3 text-sm text-slate-500">
      <span>
        {skip + 1}–{Math.min(skip + limit, total)} / {total}
      </span>
      <div className="flex items-center gap-2">
        <button className={btn} disabled={page <= 1} onClick={() => onChange(skip - limit)} aria-label="Trang trước">
          <ChevronLeft className="h-4 w-4" />
        </button>
        <span>{page} / {pages}</span>
        <button className={btn} disabled={page >= pages} onClick={() => onChange(skip + limit)} aria-label="Trang sau">
          <ChevronRight className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
};

export default Pager;
