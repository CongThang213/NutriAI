import { useState } from 'react';
import { Search, Cpu, Zap, Clock, CheckCircle, PauseCircle, MoreVertical, Plus } from 'lucide-react';
import { clsx } from 'clsx';
import StatusBadge from '../../components/admin/StatusBadge';

const mockModels = [
  { id: 1, name: 'NutriAI Vision', type: 'Vision', version: 'v2.4.1', status: 'active', accuracy: 94.2, latency: '45ms', requests: 1250000, lastUpdated: '2026-03-01' },
  { id: 2, name: 'NutriAI Nutrition', type: 'NLP', version: 'v3.1.0', status: 'active', accuracy: 91.8, latency: '120ms', requests: 980000, lastUpdated: '2026-02-28' },
  { id: 3, name: 'NutriAI Recipe', type: 'Generation', version: 'v1.8.5', status: 'active', accuracy: 88.5, latency: '380ms', requests: 450000, lastUpdated: '2026-02-15' },
  { id: 4, name: 'NutriAI Voice', type: 'Speech', version: 'v2.0.0', status: 'maintenance', accuracy: 89.2, latency: '280ms', requests: 320000, lastUpdated: '2026-03-10' },
  { id: 5, name: 'NutriAI Personalize', type: 'Recommendation', version: 'v1.5.2', status: 'active', accuracy: 86.7, latency: '95ms', requests: 720000, lastUpdated: '2026-01-20' },
  { id: 6, name: 'NutriAI Detector', type: 'Vision', version: 'v1.2.0', status: 'inactive', accuracy: 92.1, latency: '65ms', requests: 180000, lastUpdated: '2025-12-10' },
];

const AIModelsPage = () => {
  const [search, setSearch] = useState('');
  const filteredModels = mockModels.filter(model =>
    model.name.toLowerCase().includes(search.toLowerCase()) ||
    model.type.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-800">Mô hình AI</h1>
          <p className="text-sm text-slate-500">Quản lý các mô hình trí tuệ nhân tạo</p>
        </div>
        <button className="flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-600">
          <Plus className="h-4 w-4" />
          Thêm mô hình
        </button>
      </div>

      <div className="relative max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <input
          type="text"
          placeholder="Tìm mô hình..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full rounded-xl border border-slate-200 py-2.5 pl-10 pr-4 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
        />
      </div>

      <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
        {filteredModels.map((model) => (
          <div
            key={model.id}
            className="group relative rounded-2xl border border-slate-100 bg-white p-5 shadow-sm transition hover:border-emerald-200 hover:shadow-md"
          >
            <div className="mb-4 flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-500 to-emerald-600">
                  <Cpu className="h-6 w-6 text-white" />
                </div>
                <div>
                  <h3 className="font-semibold text-slate-800">{model.name}</h3>
                  <p className="text-xs text-slate-500">{model.type} • {model.version}</p>
                </div>
              </div>
              <button className="rounded-full p-1.5 text-slate-400 opacity-0 transition hover:bg-slate-100 group-hover:opacity-100">
                <MoreVertical className="h-4 w-4" />
              </button>
            </div>

            <div className="mb-4 grid grid-cols-2 gap-3">
              <div className="rounded-xl bg-slate-50 p-3">
                <div className="flex items-center gap-1.5 text-xs text-slate-500">
                  <Zap className="h-3.5 w-3.5" />
                  <span>Độ chính xác</span>
                </div>
                <p className="mt-1 text-lg font-bold text-slate-800">{model.accuracy}%</p>
              </div>
              <div className="rounded-xl bg-slate-50 p-3">
                <div className="flex items-center gap-1.5 text-xs text-slate-500">
                  <Clock className="h-3.5 w-3.5" />
                  <span>Latency</span>
                </div>
                <p className="mt-1 text-lg font-bold text-slate-800">{model.latency}</p>
              </div>
            </div>

            <div className="flex items-center justify-between border-t border-slate-100 pt-4">
              <div className="text-xs text-slate-500">
                <span className="font-medium text-slate-700">{model.requests.toLocaleString()}</span> requests
              </div>
              <StatusBadge status={model.status} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default AIModelsPage;