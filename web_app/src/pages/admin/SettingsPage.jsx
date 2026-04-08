import { useState } from 'react';
import { Settings, Globe, Zap, Users, Key, CheckCircle, XCircle, Copy, ExternalLink, Bell, Shield, Database, Cpu } from 'lucide-react';

const tabs = [
  { id: 'general', label: 'General', icon: Settings },
  { id: 'features', label: 'Tính năng', icon: Zap },
  { id: 'admins', label: 'Admin Users', icon: Users },
  { id: 'api', label: 'API & Integrations', icon: Key },
];

const adminUsers = [
  { id: 1, name: 'Admin Master', email: 'admin@nutriai.com', role: 'Super Admin', status: 'active', lastLogin: '2 giờ trước' },
  { id: 2, name: 'Nguyễn Văn A', email: 'nvana@nutriai.com', role: 'Admin', status: 'active', lastLogin: '1 ngày trước' },
  { id: 3, name: 'Trần Thị B', email: 'ttb@nutriai.com', role: 'Editor', status: 'active', lastLogin: '3 ngày trước' },
  { id: 4, name: 'Lê Văn C', email: 'lvc@nutriai.com', role: 'Viewer', status: 'inactive', lastLogin: '2 tuần trước' },
];

const apiConnections = [
  { id: 'openai', name: 'OpenAI', status: 'connected', key: 'sk-***a8s9d8f7...', lastSync: '5 phút trước' },
  { id: 'claude', name: 'Claude API', status: 'connected', key: 'sk-ant-***x7y6z5...', lastSync: '10 phút trước' },
  { id: 'firebase', name: 'Firebase', status: 'connected', key: 'AIza***8D9E2...', lastSync: '1 phút trước' },
  { id: 'stripe', name: 'Stripe', status: 'disconnected', key: null, lastSync: 'Never' },
];

const ToggleSwitch = ({ enabled, onChange }) => (
  <button
    type="button"
    onClick={() => onChange(!enabled)}
    className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:ring-offset-2 ${
      enabled ? 'bg-emerald-500' : 'bg-slate-200'
    }`}
  >
    <span
      className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${
        enabled ? 'translate-x-5' : 'translate-x-0'
      }`}
    />
  </button>
);

const SettingsPage = () => {
  const [activeTab, setActiveTab] = useState('general');
  const [settings, setSettings] = useState({
    systemName: 'NutriAI',
    timezone: 'Asia/Ho_Chi_Minh',
    logo: null,
    features: {
      autoApproveRecipes: false,
      maintenanceMode: false,
      aiChatbot: true,
      mealPlanning: true,
      socialSharing: false,
      pushNotifications: true,
    },
  });

  const handleFeatureToggle = (feature) => {
    setSettings((prev) => ({
      ...prev,
      features: {
        ...prev.features,
        [feature]: !prev.features[feature],
      },
    }));
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
  };

  const renderGeneralTab = () => (
    <div className="space-y-6">
      <div>
        <h3 className="mb-1 text-base font-semibold text-slate-800">Thông tin hệ thống</h3>
        <p className="text-sm text-slate-500">Cấu hình cơ bản cho nền tảng NutriAI</p>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6">
        <div className="space-y-5">
          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">Tên hệ thống</label>
            <input
              type="text"
              value={settings.systemName}
              onChange={(e) => setSettings((prev) => ({ ...prev, systemName: e.target.value }))}
              className="w-full max-w-md rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            />
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">Logo</label>
            <div className="flex items-center gap-4">
              <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-emerald-50 text-2xl font-bold text-emerald-600">
                N
              </div>
              <button className="rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:border-slate-300">
                Tải logo mới
              </button>
            </div>
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">Múi giờ</label>
            <select
              value={settings.timezone}
              onChange={(e) => setSettings((prev) => ({ ...prev, timezone: e.target.value }))}
              className="w-full max-w-md rounded-xl border border-slate-200 px-4 py-2.5 text-sm text-slate-700 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
            >
              <option value="Asia/Ho_Chi_Minh">Asia/Ho Chi Minh (GMT+7)</option>
              <option value="Asia/Bangkok">Asia/Bangkok (GMT+7)</option>
              <option value="Asia/Singapore">Asia/Singapore (GMT+8)</option>
              <option value="UTC">UTC</option>
            </select>
          </div>
        </div>
      </div>

      <div className="flex justify-end">
        <button className="rounded-xl bg-emerald-500 px-6 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-600">
          Lưu thay đổi
        </button>
      </div>
    </div>
  );

  const renderFeaturesTab = () => (
    <div className="space-y-6">
      <div>
        <h3 className="mb-1 text-base font-semibold text-slate-800">Cấu hình tính năng</h3>
        <p className="text-sm text-slate-500">Bật/tắt các tính năng AI và hệ thống</p>
      </div>

      <div className="grid gap-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-purple-100">
                <Zap className="h-5 w-5 text-purple-600" />
              </div>
              <div>
                <p className="font-medium text-slate-800">Auto-approve Recipes</p>
                <p className="text-xs text-slate-500">Tự động duyệt công thức thay vì chờ admin</p>
              </div>
            </div>
            <ToggleSwitch
              enabled={settings.features.autoApproveRecipes}
              onChange={() => handleFeatureToggle('autoApproveRecipes')}
            />
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-amber-100">
                <Shield className="h-5 w-5 text-amber-600" />
              </div>
              <div>
                <p className="font-medium text-slate-800">Maintenance Mode</p>
                <p className="text-xs text-slate-500">Chế độ bảo trì, tạm khóa truy cập người dùng</p>
              </div>
            </div>
            <ToggleSwitch
              enabled={settings.features.maintenanceMode}
              onChange={() => handleFeatureToggle('maintenanceMode')}
            />
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-100">
                <Cpu className="h-5 w-5 text-blue-600" />
              </div>
              <div>
                <p className="font-medium text-slate-800">AI Chatbot</p>
                <p className="text-xs text-slate-500">Cho phép người dùng chat với AI nutritionist</p>
              </div>
            </div>
            <ToggleSwitch
              enabled={settings.features.aiChatbot}
              onChange={() => handleFeatureToggle('aiChatbot')}
            />
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-100">
                <Database className="h-5 w-5 text-emerald-600" />
              </div>
              <div>
                <p className="font-medium text-slate-800">Meal Planning</p>
                <p className="text-xs text-slate-500">Tính năng lập kế hoạch bữa ăn tự động</p>
              </div>
            </div>
            <ToggleSwitch
              enabled={settings.features.mealPlanning}
              onChange={() => handleFeatureToggle('mealPlanning')}
            />
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-rose-100">
                <Bell className="h-5 w-5 text-rose-600" />
              </div>
              <div>
                <p className="font-medium text-slate-800">Push Notifications</p>
                <p className="text-xs text-slate-500">Gửi thông báo nhắc nhở dinh dưỡng</p>
              </div>
            </div>
            <ToggleSwitch
              enabled={settings.features.pushNotifications}
              onChange={() => handleFeatureToggle('pushNotifications')}
            />
          </div>
        </div>
      </div>
    </div>
  );

  const renderAdminsTab = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="mb-1 text-base font-semibold text-slate-800">Quản lý Admin</h3>
          <p className="text-sm text-slate-500">Danh sách tài khoản có quyền quản trị</p>
        </div>
        <button className="flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-600">
          <Users className="h-4 w-4" />
          Mời Admin
        </button>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white overflow-hidden">
        <table className="w-full">
          <thead className="bg-slate-50">
            <tr>
              <th className="px-5 py-3 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">Người dùng</th>
              <th className="px-5 py-3 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">Vai trò</th>
              <th className="px-5 py-3 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">Trạng thái</th>
              <th className="px-5 py-3 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">Đăng nhập cuối</th>
              <th className="px-5 py-3"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {adminUsers.map((user) => (
              <tr key={user.id} className="hover:bg-slate-50">
                <td className="px-5 py-4">
                  <div className="flex items-center gap-3">
                    <div className="flex h-9 w-9 items-center justify-center rounded-full bg-emerald-100 text-xs font-semibold text-emerald-600">
                      {user.name.split(' ').map(n => n[0]).join('')}
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-800">{user.name}</p>
                      <p className="text-xs text-slate-500">{user.email}</p>
                    </div>
                  </div>
                </td>
                <td className="px-5 py-4">
                  <span className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium ${
                    user.role === 'Super Admin' ? 'bg-purple-50 text-purple-600' :
                    user.role === 'Admin' ? 'bg-blue-50 text-blue-600' :
                    'bg-slate-100 text-slate-600'
                  }`}>
                    {user.role}
                  </span>
                </td>
                <td className="px-5 py-4">
                  <span className={`inline-flex items-center gap-1 text-xs font-medium ${
                    user.status === 'active' ? 'text-emerald-600' : 'text-slate-500'
                  }`}>
                    {user.status === 'active' ? (
                      <CheckCircle className="h-3.5 w-3.5" />
                    ) : (
                      <XCircle className="h-3.5 w-3.5" />
                    )}
                    {user.status === 'active' ? 'Hoạt động' : 'Không hoạt động'}
                  </span>
                </td>
                <td className="px-5 py-4 text-sm text-slate-500">{user.lastLogin}</td>
                <td className="px-5 py-4">
                  <button className="rounded-lg p-2 text-slate-400 hover:bg-slate-100 hover:text-slate-600">
                    <Settings className="h-4 w-4" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );

  const renderApiTab = () => (
    <div className="space-y-6">
      <div>
        <h3 className="mb-1 text-base font-semibold text-slate-800">API & Tích hợp</h3>
        <p className="text-sm text-slate-500">Quản lý API keys và kết nối dịch vụ bên ngoài</p>
      </div>

      <div className="grid gap-4">
        {apiConnections.map((conn) => (
          <div key={conn.id} className="rounded-2xl border border-slate-200 bg-white p-5">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-4">
                <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${
                  conn.status === 'connected' ? 'bg-emerald-100' : 'bg-slate-100'
                }`}>
                  <Key className={`h-5 w-5 ${conn.status === 'connected' ? 'text-emerald-600' : 'text-slate-400'}`} />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <p className="font-medium text-slate-800">{conn.name}</p>
                    {conn.status === 'connected' ? (
                      <span className="flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-600">
                        <CheckCircle className="h-3 w-3" />
                        Connected
                      </span>
                    ) : (
                      <span className="flex items-center gap-1 rounded-full bg-rose-50 px-2 py-0.5 text-xs font-medium text-rose-600">
                        <XCircle className="h-3 w-3" />
                        Disconnected
                      </span>
                    )}
                  </div>
                  {conn.key && (
                    <div className="mt-2 flex items-center gap-2">
                      <code className="rounded-lg bg-slate-100 px-3 py-1.5 text-xs font-mono text-slate-600">
                        {conn.key}
                      </code>
                      <button
                        onClick={() => copyToClipboard(conn.key)}
                        className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-600"
                      >
                        <Copy className="h-4 w-4" />
                      </button>
                    </div>
                  )}
                  <p className="mt-1 text-xs text-slate-400">Sync lần cuối: {conn.lastSync}</p>
                </div>
              </div>
              {conn.status === 'connected' ? (
                <button className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-600 transition hover:border-slate-300">
                  Cấu hình
                </button>
              ) : (
                <button className="rounded-xl bg-emerald-500 px-4 py-2 text-sm font-medium text-white transition hover:bg-emerald-600">
                  Kết nối
                </button>
              )}
            </div>
          </div>
        ))}
      </div>

      <div className="rounded-2xl border border-slate-200 bg-slate-50/50 p-5">
        <div className="flex items-center justify-between">
          <div>
            <p className="font-medium text-slate-800">Tạo API Key mới</p>
            <p className="text-xs text-slate-500">Tạo key để truy cập NutriAI API</p>
          </div>
          <button className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:border-slate-300">
            <Key className="h-4 w-4" />
            Tạo Key
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-bold text-slate-800">Cài đặt hệ thống</h1>
        <p className="text-sm text-slate-500">Quản lý cấu hình và tùy chỉnh nền tảng</p>
      </div>

      <div className="flex flex-col gap-5 lg:flex-row">
        <div className="w-full lg:w-64 flex-shrink-0">
          <nav className="flex flex-row gap-1 overflow-x-auto lg:flex-col lg:gap-2 lg:rounded-2xl lg:bg-white lg:p-2 lg:border lg:border-slate-200">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex flex-1 items-center gap-3 rounded-xl px-4 py-3 text-left transition lg:flex-none ${
                    isActive
                      ? 'bg-emerald-50 text-emerald-700'
                      : 'text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  <Icon className={`h-5 w-5 ${isActive ? 'text-emerald-600' : 'text-slate-400'}`} />
                  <span className="text-sm font-medium">{tab.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        <div className="flex-1">
          {activeTab === 'general' && renderGeneralTab()}
          {activeTab === 'features' && renderFeaturesTab()}
          {activeTab === 'admins' && renderAdminsTab()}
          {activeTab === 'api' && renderApiTab()}
        </div>
      </div>
    </div>
  );
};

export default SettingsPage;