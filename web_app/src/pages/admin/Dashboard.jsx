import { Users, Utensils, Activity, TrendingUp } from 'lucide-react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
} from 'recharts';
import StatCard from '../../components/admin/StatCard';

const userGrowthData = [
  { month: 'T1', users: 1200 },
  { month: 'T2', users: 1450 },
  { month: 'T3', users: 1680 },
  { month: 'T4', users: 1920 },
  { month: 'T5', users: 2350 },
  { month: 'T6', users: 2800 },
  { month: 'T7', users: 3200 },
  { month: 'T8', users: 3650 },
  { month: 'T9', users: 4100 },
  { month: 'T10', users: 4560 },
  { month: 'T11', users: 5200 },
  { month: 'T12', users: 6000 },
];

const dailyActivityData = [
  { day: 'T2', meals: 450, scans: 320 },
  { day: 'T3', meals: 520, scans: 410 },
  { day: 'T4', meals: 480, scans: 380 },
  { day: 'T5', meals: 610, scans: 520 },
  { day: 'T6', meals: 550, scans: 440 },
  { day: 'T7', meals: 670, scans: 580 },
  { day: 'CN', meals: 380, scans: 290 },
];

const Dashboard = () => {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="Tổng người dùng"
          value="6,000"
          change="+12.5%"
          changeType="positive"
          icon={Users}
        />
        <StatCard
          title="Lượt quét thực phẩm"
          value="24,350"
          change="+8.2%"
          changeType="positive"
          icon={Activity}
        />
        <StatCard
          title="Công thức nấu ăn"
          value="1,280"
          change="+3.1%"
          changeType="positive"
          icon={Utensils}
        />
        <StatCard
          title="Tăng trưởng tháng"
          value="+840"
          change="+15.3%"
          changeType="positive"
          icon={TrendingUp}
        />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm">
          <h3 className="mb-1 text-base font-semibold text-slate-800">Tăng trưởng người dùng</h3>
          <p className="mb-6 text-xs text-slate-500">Số lượng người dùng đăng ký theo tháng</p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={userGrowthData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="month" tick={{ fontSize: 12, fill: '#64748b' }} axisLine={{ stroke: '#e2e8f0' }} />
                <YAxis tick={{ fontSize: 12, fill: '#64748b' }} axisLine={{ stroke: '#e2e8f0' }} />
                <Tooltip
                  contentStyle={{
                    borderRadius: '12px',
                    border: 'none',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="users"
                  stroke="#10b981"
                  strokeWidth={3}
                  dot={{ fill: '#10b981', strokeWidth: 2, r: 4 }}
                  activeDot={{ r: 6, fill: '#059669' }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-100 bg-white p-6 shadow-sm">
          <h3 className="mb-1 text-base font-semibold text-slate-800">Hoạt động hàng ngày</h3>
          <p className="mb-6 text-xs text-slate-500">Số lượt quét thực phẩm và ghi nhận bữa ăn</p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dailyActivityData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
                <XAxis dataKey="day" tick={{ fontSize: 12, fill: '#64748b' }} axisLine={{ stroke: '#e2e8f0' }} />
                <YAxis tick={{ fontSize: 12, fill: '#64748b' }} axisLine={{ stroke: '#e2e8f0' }} />
                <Tooltip
                  contentStyle={{
                    borderRadius: '12px',
                    border: 'none',
                    boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
                  }}
                />
                <Bar dataKey="meals" fill="#10b981" radius={[6, 6, 0, 0]} name="Bữa ăn" />
                <Bar dataKey="scans" fill="#3b82f6" radius={[6, 6, 0, 0]} name="Quét thực phẩm" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;