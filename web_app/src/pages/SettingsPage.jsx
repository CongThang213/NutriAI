import React, { useState } from 'react';
import { 
  Settings, Palette, Globe, Bell, Shield, HelpCircle, 
  Download, Trash2, ChevronRight, Moon, Sun, Monitor,
  Smartphone, Watch, Wifi, Cloud, Database, Key,
  CheckCircle, AlertCircle, RefreshCw, ExternalLink,
  Mail, MessageSquare, Phone, Clock
} from 'lucide-react';
import PageTransition from '../components/PageTransition';

const languages = [
  { code: 'vi', name: 'Tiếng Việt', flag: '🇻🇳' },
  { code: 'en', name: 'English', flag: '🇺🇸' },
];

const themes = [
  { id: 'dark', name: 'Tối', icon: Moon },
  { id: 'light', name: 'Sáng', icon: Sun },
  { id: 'system', name: 'Hệ thống', icon: Monitor },
];

const appSettings = [
  { 
    id: 'language', 
    title: 'Ngôn ngữ', 
    desc: 'Chọn ngôn ngữ hiển thị',
    icon: Globe,
    type: 'select',
    options: languages,
    current: 'vi'
  },
  { 
    id: 'theme', 
    title: 'Giao diện', 
    desc: 'Chọn chế độ màu sắc',
    icon: Palette,
    type: 'select',
    options: themes,
    current: 'dark'
  },
  { 
    id: 'units', 
    title: 'Đơn vị đo', 
    desc: 'Metric hoặc Imperial',
    icon: Settings,
    type: 'select',
    options: [
      { id: 'metric', name: 'Metric (kg, cm)' },
      { id: 'imperial', name: 'Imperial (lb, in)' }
    ],
    current: 'metric'
  },
  { 
    id: 'timezone', 
    title: 'Múi giờ', 
    desc: 'Chọn múi giờ',
    icon: Clock,
    type: 'select',
    options: [
      { id: 'GMT+7', name: 'GMT+7 (Việt Nam)' },
      { id: 'GMT+8', name: 'GMT+8' },
      { id: 'GMT+9', name: 'GMT+9' }
    ],
    current: 'GMT+7'
  },
];

const notificationSettings = [
  { id: 'mealReminder', title: 'Nhắc nhở bữa ăn', desc: 'Thông báo trước mỗi bữa ăn', enabled: true },
  { id: 'waterReminder', title: 'Nhắc nhở uống nước', desc: 'Nhắc uống nước mỗi 2 giờ', enabled: true },
  { id: 'weeklyReport', title: 'Báo cáo tuần', desc: 'Tổng kết dinh dưỡng hàng tuần', enabled: true },
  { id: 'achievements', title: 'Thông báo thành tựu', desc: 'Khi đạt huy hiệu mới', enabled: true },
  { id: 'promotions', title: 'Tin khuyến mãi', desc: 'Ưu đãi từ NutriAI', enabled: false },
  { id: 'emailNotifications', title: 'Email notifications', desc: 'Nhận thông báo qua email', enabled: true },
  { id: 'pushNotifications', title: 'Push notifications', desc: 'Nhận thông báo đẩy', enabled: true },
];

const privacySettings = [
  { id: 'profileVisible', title: 'Hồ sơ công khai', desc: 'Cho phép người khác xem hồ sơ', enabled: false },
  { id: 'showWeight', title: 'Hiển thị cân nặng', desc: 'Hiển thị cân nặng công khai', enabled: false },
  { id: 'showMeals', title: 'Chế độ ăn công khai', desc: 'Cho phép xem bữa ăn', enabled: true },
  { id: 'shareProgress', title: 'Chia sẻ tiến độ', desc: 'Chia sẻ lên mạng xã hội', enabled: false },
  { id: 'analytics', title: 'Phân tích dữ liệu', desc: 'Cho phép thu thập dữ liệu ẩn danh', enabled: true },
];

const syncSettings = [
  { id: 'cloudSync', title: 'Đồng bộ đám mây', desc: 'Tự động đồng bộ dữ liệu', enabled: true, icon: Cloud },
  { id: 'wifiOnly', title: 'Chỉ qua WiFi', desc: 'Chỉ đồng bộ khi có WiFi', enabled: true, icon: Wifi },
  { id: 'autoBackup', title: 'Sao lưu tự động', desc: 'Sao lưu dữ liệu hàng ngày', enabled: true, icon: Database },
];

const SettingsPage = () => {
  const [activeTab, setActiveTab] = useState('general');
  const [appConfig, setAppConfig] = useState({
    language: 'vi',
    theme: 'dark',
    units: 'metric',
    timezone: 'GMT+7'
  });
  const [notifications, setNotifications] = useState(notificationSettings);
  const [privacy, setPrivacy] = useState(privacySettings);
  const [sync, setSync] = useState(syncSettings);

  const tabs = [
    { id: 'general', label: 'Chung', icon: Settings },
    { id: 'notifications', label: 'Thông báo', icon: Bell },
    { id: 'privacy', label: 'Quyền riêng tư', icon: Shield },
    { id: 'sync', title: 'Đồng bộ', icon: RefreshCw },
    { id: 'about', label: 'Về ứng dụng', icon: HelpCircle },
  ];

  const toggleSetting = (id, list, setList) => {
    setList(list.map(item => 
      item.id === id ? { ...item, enabled: !item.enabled } : item
    ));
  };

  const renderToggle = (item, list, setList) => (
    <button
      onClick={() => toggleSetting(item.id, list, setList)}
      className={`relative w-12 h-6 rounded-full transition-colors ${item.enabled ? 'bg-primary' : 'bg-slate-200'}`}
    >
      <div className={`absolute top-1 w-4 h-4 bg-white rounded-full transition-transform ${item.enabled ? 'translate-x-7' : 'translate-x-1'}`}></div>
    </button>
  );

  return (
    <PageTransition>
      <div className="min-h-screen bg-slate-50 text-slate-800 p-6 md:p-8 pb-24">
        
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2">Cài đặt</h1>
          <p className="text-slate-500">Quản lý cấu hình ứng dụng</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          
          {/* Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-slate-50 rounded-2xl p-4 border border-slate-200 sticky top-24">
              <nav className="space-y-1">
                {tabs.map((tab) => {
                  const Icon = tab.icon;
                  return (
                    <button
                      key={tab.id}
                      onClick={() => setActiveTab(tab.id)}
                      className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
                        activeTab === tab.id
                          ? 'bg-primary/10 text-primary font-medium border border-primary/20'
                          : 'text-slate-500 hover:bg-slate-100 hover:text-slate-900'
                      }`}
                    >
                      <Icon size={18} />
                      {tab.label}
                    </button>
                  );
                })}
              </nav>
            </div>
          </div>

          {/* Content */}
          <div className="lg:col-span-3">
            
            {/* General Tab */}
            {activeTab === 'general' && (
              <div className="space-y-6">
                <section className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-primary rounded-full"></span>
                    Cài đặt chung
                  </h3>
                  
                  <div className="space-y-4">
                    {appSettings.map((setting) => {
                      const Icon = setting.icon;
                      return (
                        <div key={setting.id} className="flex items-center justify-between p-4 bg-slate-50 rounded-xl">
                          <div className="flex items-center gap-4">
                            <div className="p-3 bg-slate-100 rounded-xl">
                              <Icon size={20} className="text-slate-500" />
                            </div>
                            <div>
                              <h4 className="font-medium text-slate-800">{setting.title}</h4>
                              <p className="text-xs text-slate-500">{setting.desc}</p>
                            </div>
                          </div>
                          <select 
                            value={appConfig[setting.id]}
                            onChange={(e) => setAppConfig({...appConfig, [setting.id]: e.target.value})}
                            className="bg-slate-100 border border-slate-200 rounded-lg px-3 py-2 text-slate-800 text-sm focus:outline-none focus:border-primary"
                          >
                            {setting.options.map(opt => (
                              <option key={opt.id || opt.code} value={opt.id || opt.code}>
                                {opt.name || opt.title}
                              </option>
                            ))}
                          </select>
                        </div>
                      );
                    })}
                  </div>
                </section>

                {/* Device Settings */}
                <section className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-blue-500 rounded-full"></span>
                    Thiết bị
                  </h3>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <DeviceCard 
                      icon={<Smartphone size={24} />}
                      name="iPhone 14 Pro"
                      status="Đã kết nối"
                      connected
                    />
                    <DeviceCard 
                      icon={<Watch size={24} />}
                      name="Apple Watch"
                      status="Chưa kết nối"
                    />
                    <DeviceCard 
                      icon={<Smartphone size={24} />}
                      name="Samsung Galaxy"
                      status="Chưa kết nối"
                    />
                  </div>

                  <button className="mt-4 w-full p-4 border-2 border-dashed border-slate-200 rounded-xl text-slate-500 hover:border-primary hover:text-primary transition-colors flex items-center justify-center gap-2">
                    <ExternalLink size={18} />
                    Thêm thiết bị mới
                  </button>
                </section>
              </div>
            )}

            {/* Notifications Tab */}
            {activeTab === 'notifications' && (
              <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                  <span className="w-1 h-6 bg-yellow-500 rounded-full"></span>
                  Cài đặt thông báo
                </h3>
                
                <div className="space-y-3">
                  {notifications.map((item) => (
                    <div key={item.id} className="flex items-center justify-between p-4 bg-slate-50 rounded-xl">
                      <div>
                        <h4 className="font-medium text-slate-800">{item.title}</h4>
                        <p className="text-xs text-slate-500">{item.desc}</p>
                      </div>
                      {renderToggle(item, notifications, setNotifications)}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Privacy Tab */}
            {activeTab === 'privacy' && (
              <div className="space-y-6">
                <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-purple-500 rounded-full"></span>
                    Quyền riêng tư
                  </h3>
                  
                  <div className="space-y-3">
                    {privacy.map((item) => (
                      <div key={item.id} className="flex items-center justify-between p-4 bg-slate-50 rounded-xl">
                        <div>
                          <h4 className="font-medium text-slate-800">{item.title}</h4>
                          <p className="text-xs text-slate-500">{item.desc}</p>
                        </div>
                        {renderToggle(item, privacy, setPrivacy)}
                      </div>
                    ))}
                  </div>
                </div>

                <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-red-500 rounded-full"></span>
                    Dữ liệu
                  </h3>
                  
                  <div className="space-y-4">
                    <button className="w-full flex items-center justify-between p-4 bg-slate-50 rounded-xl hover:bg-slate-100 transition-colors">
                      <div className="flex items-center gap-3">
                        <Download size={20} className="text-primary" />
                        <div className="text-left">
                          <h4 className="font-medium text-slate-800">Xuất dữ liệu</h4>
                          <p className="text-xs text-slate-500">Tải toàn bộ dữ liệu của bạn</p>
                        </div>
                      </div>
                      <ChevronRight size={18} className="text-slate-500" />
                    </button>

                    <button className="w-full flex items-center justify-between p-4 bg-slate-50 rounded-xl hover:bg-slate-100 transition-colors">
                      <div className="flex items-center gap-3">
                        <Trash2 size={20} className="text-red-600" />
                        <div className="text-left">
                          <h4 className="font-medium text-slate-800">Xóa dữ liệu</h4>
                          <p className="text-xs text-slate-500">Xóa tất cả dữ liệu trên thiết bị</p>
                        </div>
                      </div>
                      <ChevronRight size={18} className="text-slate-500" />
                    </button>
                  </div>
                </div>
              </div>
            )}

            {/* Sync Tab */}
            {activeTab === 'sync' && (
              <div className="space-y-6">
                <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-green-500 rounded-full"></span>
                    Đồng bộ & Sao lưu
                  </h3>
                  
                  <div className="space-y-3">
                    {sync.map((item) => {
                      const Icon = item.icon;
                      return (
                        <div key={item.id} className="flex items-center justify-between p-4 bg-slate-50 rounded-xl">
                          <div className="flex items-center gap-3">
                            <div className="p-2 bg-slate-100 rounded-lg">
                              <Icon size={18} className="text-slate-500" />
                            </div>
                            <div>
                              <h4 className="font-medium text-slate-800">{item.title}</h4>
                              <p className="text-xs text-slate-500">{item.desc}</p>
                            </div>
                          </div>
                          {renderToggle(item, sync, setSync)}
                        </div>
                      );
                    })}
                  </div>
                </div>

                <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                  <h3 className="text-lg font-bold mb-6">Sao lưu gần nhất</h3>
                  
                  <div className="space-y-3">
                    <BackupItem date="Hôm nay, 10:30" status="Hoàn thành" />
                    <BackupItem date="Hôm qua, 10:30" status="Hoàn thành" />
                    <BackupItem date="17/12/2024, 10:30" status="Hoàn thành" />
                  </div>

                  <button className="mt-4 w-full py-3 bg-primary text-dark-900 font-bold rounded-xl hover:bg-green-400 transition-colors">
                    Sao lưu ngay
                  </button>
                </div>
              </div>
            )}

            {/* About Tab */}
            {activeTab === 'about' && (
              <div className="space-y-6">
                <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200 text-center">
                  <div className="w-20 h-20 mx-auto mb-4 bg-primary rounded-2xl flex items-center justify-center text-dark-900 font-bold text-3xl shadow-lg shadow-primary/30">
                    N
                  </div>
                  <h2 className="text-2xl font-bold">NutriAI</h2>
                  <p className="text-slate-500 mb-4">Phiên bản 1.0.0</p>
                  <div className="flex justify-center gap-4">
                    <span className="px-3 py-1 bg-primary/10 text-primary rounded-full text-sm">Beta</span>
                    <span className="px-3 py-1 bg-blue-500/10 text-blue-600 rounded-full text-sm">Cập nhật mới</span>
                  </div>
                </div>

                <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                  <h3 className="text-lg font-bold mb-6">Liên hệ hỗ trợ</h3>
                  
                  <div className="space-y-3">
                    <ContactItem icon={<Mail size={18} />} title="Email" desc="support@nutriai.com" />
                    <ContactItem icon={<MessageSquare size={18} />} title="Chat" desc="Trò chuyện trực tuyến" />
                    <ContactItem icon={<Phone size={18} />} title="Hotline" desc="1900 xxxx" />
                  </div>
                </div>

                <div className="bg-slate-50 rounded-2xl p-6 border border-slate-200">
                  <h3 className="text-lg font-bold mb-4">Thông tin pháp lý</h3>
                  <div className="space-y-2">
                    <LegalLink label="Điều khoản sử dụng" />
                    <LegalLink label="Chính sách bảo mật" />
                    <LegalLink label="Điều khoản hoàn tiền" />
                    <LegalLink label="Giấy phép mã nguồn" />
                  </div>
                </div>

                <div className="text-center text-slate-500 text-sm">
                  <p>© 2024 NutriAI. Tất cả quyền được bảo lưu.</p>
                  <p className="mt-1">Made with ❤️ in Vietnam</p>
                </div>
              </div>
            )}

          </div>
        </div>
      </div>
    </PageTransition>
  );
};

// Sub-components
const DeviceCard = ({ icon, name, status, connected }) => (
  <div className="flex items-center justify-between p-4 bg-slate-50 rounded-xl">
    <div className="flex items-center gap-3">
      <div className="p-3 bg-slate-100 rounded-xl text-slate-500">
        {icon}
      </div>
      <div>
        <h4 className="font-medium text-slate-800">{name}</h4>
        <p className={`text-xs ${connected ? 'text-green-600' : 'text-slate-500'}`}>{status}</p>
      </div>
    </div>
    {connected && <CheckCircle size={18} className="text-green-600" />}
  </div>
);

const BackupItem = ({ date, status }) => (
  <div className="flex items-center justify-between p-3 bg-slate-50 rounded-xl">
    <span className="text-slate-500 text-sm">{date}</span>
    <div className="flex items-center gap-2">
      <CheckCircle size={14} className="text-green-600" />
      <span className="text-green-600 text-sm">{status}</span>
    </div>
  </div>
);

const ContactItem = ({ icon, title, desc }) => (
  <button className="w-full flex items-center gap-4 p-4 bg-slate-50 rounded-xl hover:bg-slate-100 transition-colors">
    <div className="p-3 bg-slate-100 rounded-xl text-primary">
      {icon}
    </div>
    <div className="text-left flex-1">
      <h4 className="font-medium text-slate-800">{title}</h4>
      <p className="text-xs text-slate-500">{desc}</p>
    </div>
    <ChevronRight size={18} className="text-slate-500" />
  </button>
);

const LegalLink = ({ label }) => (
  <button className="w-full flex items-center justify-between p-3 text-slate-500 hover:text-slate-900 transition-colors">
    <span>{label}</span>
    <ChevronRight size={16} />
  </button>
);

export default SettingsPage;