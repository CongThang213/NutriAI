// Bảng hiển thị thuần; phân trang do trang cha xử lý (server-side).
const DataTable = ({ columns, data, loading = false, emptyText = 'Không có dữ liệu' }) => (
  <div className="overflow-x-auto rounded-2xl border border-slate-100 bg-white shadow-sm">
    <table className="w-full min-w-[600px] text-left">
      <thead>
        <tr className="border-b border-slate-100 bg-slate-50/50">
          {columns.map((col) => (
            <th key={col.key} className="px-5 py-4 text-xs font-semibold uppercase tracking-wider text-slate-500">
              {col.header}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {loading ? (
          <tr>
            <td colSpan={columns.length} className="px-5 py-12 text-center text-sm text-slate-400">Đang tải...</td>
          </tr>
        ) : data.length === 0 ? (
          <tr>
            <td colSpan={columns.length} className="px-5 py-12 text-center text-sm text-slate-400">{emptyText}</td>
          </tr>
        ) : (
          data.map((row, i) => (
            <tr key={row.id ?? i} className="border-b border-slate-50 transition hover:bg-slate-50/80">
              {columns.map((col) => (
                <td key={col.key} className="px-5 py-4 text-sm text-slate-700">
                  {col.render ? col.render(row[col.key], row) : row[col.key]}
                </td>
              ))}
            </tr>
          ))
        )}
      </tbody>
    </table>
  </div>
);

export default DataTable;
