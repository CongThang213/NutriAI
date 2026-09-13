import React, { useEffect, useState } from 'react';
import { 
  User, Mail, Phone, Calendar, Ruler, Weight, 
  Activity, Award, Camera, ChevronRight, Save, X, 
  Bell, Lock, Heart, Target, TrendingUp, BadgeCheck,
  Instagram, Facebook, Github, Twitter, LogOut, HelpCircle
} from 'lucide-react';
import PageTransition from '../components/PageTransition';
import { useAuth } from '../contexts/useAuth';
import { getApiErrorMessage } from '../api/httpClient';
import { getActiveGoalApi, getLatestWeightApi, getMyProfileApi, updateMyProfileApi } from '../api/userApi';

const genderToUi = {
  male: 'Nam',
  female: 'Nữ',
  other: 'Khác',
};

const genderToApi = {
  Nam: 'male',
  Nữ: 'female',
  Khác: 'other',
};

const activityLevelOptions = [
  { value: 'sedentary', label: 'Ít vận động' },
  { value: 'lightly_active', label: 'Vừa phải (1-3 ngày/tuần)' },
  { value: 'moderately_active', label: 'Năng động (3-5 ngày/tuần)' },
  { value: 'very_active', label: 'Rất năng động (5-7 ngày/tuần)' },
  { value: 'extra_active', label: 'Cường độ cao (2 buổi/ngày)' },
];

const goalTypeLabels = {
  weight_loss: 'Giảm cân',
  weight_gain: 'Tăng cân',
  maintain: 'Giữ cân',
  healthy_lifestyle: 'Ăn uống lành mạnh',
};

const achievements = [
  { id: 1, name: 'Khởi đầu', desc: 'Hoàn thành hồ sơ', icon: '🌟', earned: true },
  { id: 2, name: '7 ngày streak', desc: 'Duy trì 7 ngày liên tiếp', icon: '🔥', earned: true },
  { id: 3, name: 'Giảm 1kg', desc: 'Đạt mục tiêu giảm cân', icon: '⚖️', earned: true },
  { id: 4, name: '30 ngày streak', desc: 'Duy trì 30 ngày', icon: '💎', earned: false },
  { id: 5, name: 'Đầu bếp', desc: 'Thêm 10 công thức', icon: '👨‍🍳', earned: false },
  { id: 6, name: 'Siêu nhân', desc: 'Đạt tất cả huy hiệu', icon: '🦸', earned: false },
];

const ProfilePage = () => {
  const { user } = useAuth();
  const [dietTags, setDietTags] = useState(['Low Carb', 'Eat Clean']);
  const [allergyTags, setAllergyTags] = useState(['Hải sản']);
  const [activeSection, setActiveSection] = useState('profile');
  const [profileLoading, setProfileLoading] = useState(true);
  const [goalData, setGoalData] = useState(null);

  // Form state
  const [formData, setFormData] = useState({
    name: '',
    birthDate: '',
    gender: 'Khác',
    phone: '',
    email: '',
    height: '',
    weight: '',
    activityLevel: 'moderately_active',
    goalWeight: '',
    goalType: '',
  });

  const [errors, setErrors] = useState({});
  const [isSaving, setIsSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState('');

  useEffect(() => {
    let active = true;

    const loadProfileData = async () => {
      const [profileResult, goalResult, latestWeightResult] = await Promise.allSettled([
        getMyProfileApi(),
        getActiveGoalApi(),
        getLatestWeightApi(),
      ]);

      if (!active) {
        return;
      }

      const profile = profileResult.status === 'fulfilled' ? profileResult.value : null;
      const activeGoal = goalResult.status === 'fulfilled' ? goalResult.value : null;
      const latestWeight = latestWeightResult.status === 'fulfilled' ? latestWeightResult.value : null;

      setGoalData(activeGoal);

      setFormData((prev) => ({
        ...prev,
        name: user?.name || profile?.full_name || '',
        email: user?.email || profile?.email || '',
        birthDate: profile?.date_of_birth || '',
        gender: genderToUi[profile?.gender] || 'Khác',
        height: profile?.height_cm ? String(profile.height_cm) : '',
        weight: latestWeight?.weight_kg ? String(latestWeight.weight_kg) : '',
        activityLevel: profile?.activity_level || 'moderately_active',
        goalWeight: activeGoal?.target_weight_kg ? String(activeGoal.target_weight_kg) : '',
        goalType: activeGoal?.goal_type ? (goalTypeLabels[activeGoal.goal_type] || activeGoal.goal_type) : '',
      }));

      setProfileLoading(false);
    };

    loadProfileData();

    return () => {
      active = false;
    };
  }, [user]);

  // Notification settings
  const [notifications, setNotifications] = useState({
    mealReminder: true,
    waterReminder: true,
    weeklyReport: true,
    achievements: true,
    promotions: false
  });

  // Privacy settings
  const [privacy, setPrivacy] = useState({
    profileVisible: true,
    showWeight: false,
    showMeals: true,
    shareProgress: false
  });

  const validateForm = () => {
    const newErrors = {};
    if (formData.height && (isNaN(formData.height) || formData.height < 100 || formData.height > 250)) {
      newErrors.height = 'Chiều cao phải từ 100-250 cm';
    }
    if (formData.weight && (isNaN(formData.weight) || formData.weight < 30 || formData.weight > 200)) {
      newErrors.weight = 'Cân nặng phải từ 30-200 kg';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    if (errors[field]) setErrors(prev => ({ ...prev, [field]: '' }));
  };

  const handleSave = async () => {
    if (!validateForm()) return;
    setIsSaving(true);

    try {
      await updateMyProfileApi({
        date_of_birth: formData.birthDate || null,
        gender: genderToApi[formData.gender] || null,
        height_cm: formData.height ? Number(formData.height) : null,
        activity_level: formData.activityLevel || null,
      });

      setSaveMessage('Đã lưu hồ sơ sức khỏe thành công.');
    } catch (error) {
      setSaveMessage(getApiErrorMessage(error, 'Không thể lưu hồ sơ. Vui lòng thử lại.'));
    } finally {
      setIsSaving(false);
      setTimeout(() => setSaveMessage(''), 3000);
    }
  };

  const toggleTag = (tag, list, setList) => {
    if (list.includes(tag)) setList(list.filter(t => t !== tag));
    else setList([...list, tag]);
  };

  const toggleNotification = (key) => {
    setNotifications(prev => ({ ...prev, [key]: !prev[key] }));
  };

  const togglePrivacy = (key) => {
    setPrivacy(prev => ({ ...prev, [key]: !prev[key] }));
  };

  // Calculate BMI
  const bmi = (formData.weight / Math.pow(formData.height / 100, 2)).toFixed(1);
  const getBMICategory = (bmi) => {
    if (bmi < 18.5) return { label: 'Thiếu cân', color: 'text-yellow-400' };
    if (bmi < 25) return { label: 'Bình thường', color: 'text-green-400' };
    if (bmi < 30) return { label: 'Thừa cân', color: 'text-orange-400' };
    return { label: 'Béo phì', color: 'text-red-400' };
  };
  const bmiCategory = getBMICategory(bmi);

  const startingWeight = Number(goalData?.current_weight_kg || 0);
  const currentWeight = Number(formData.weight || 0);
  const targetWeight = Number(goalData?.target_weight_kg || formData.goalWeight || 0);
  const totalDistance = startingWeight && targetWeight ? Math.abs(targetWeight - startingWeight) : 0;
  const completedDistance = totalDistance ? Math.min(totalDistance, Math.abs(currentWeight - startingWeight)) : 0;
  const goalProgressPercent = totalDistance ? Math.min(100, Math.round((completedDistance / totalDistance) * 100)) : 0;
  const remainingWeight = targetWeight && currentWeight ? Math.abs(targetWeight - currentWeight) : 0;

  return (
    <PageTransition>
      <div className="min-h-screen bg-dark-900 text-white p-6 md:p-8 pb-24">
        
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2">Hồ sơ cá nhân</h1>
          <p className="text-gray-400">Quản lý thông tin và thiết lập mục tiêu sức khỏe của bạn</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          
          {/* LEFT COLUMN: Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-dark-800 rounded-2xl p-6 border border-dark-700 sticky top-24">
              {/* Avatar */}
              <div className="flex flex-col items-center text-center mb-6">
                <div className="relative mb-4 group cursor-pointer">
                  <div className="w-28 h-28 rounded-full overflow-hidden border-4 border-dark-900 ring-2 ring-primary">
                    <img 
                      src="https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?auto=format&fit=crop&q=80&w=200" 
                      alt="User" 
                      className="w-full h-full object-cover"
                    />
                  </div>
                  <div className="absolute inset-0 bg-black/50 rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                    <Camera size={24} className="text-white"/>
                  </div>
                  <div className="absolute bottom-0 right-0 bg-primary text-dark-900 p-1.5 rounded-full border-2 border-dark-800">
                    <Award size={16} />
                  </div>
                </div>
                
                <h2 className="text-xl font-bold">{formData.name || 'Người dùng'}</h2>
                <p className="text-gray-400 text-sm mb-3">{formData.email || '-'}</p>
                <div className="flex items-center gap-2">
                  <span className="bg-yellow-500/10 text-yellow-500 text-xs font-bold px-3 py-1 rounded-full border border-yellow-500/20">
                    Thành viên Pro
                  </span>
                  <BadgeCheck size={18} className="text-blue-400" />
                </div>
              </div>

              {/* Profile Completion */}
              <div className="mb-6">
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-gray-400">Hoàn thiện hồ sơ</span>
                  <span className="text-primary font-bold">85%</span>
                </div>
                <div className="h-2 w-full bg-dark-900 rounded-full overflow-hidden">
                  <div className="h-full bg-primary rounded-full w-[85%]"></div>
                </div>
              </div>

              {/* BMI Card */}
              <div className="bg-dark-900 rounded-xl p-4 mb-6">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-gray-400 text-sm">Chỉ số BMI</span>
                  <span className={`font-bold ${bmiCategory.color}`}>{bmiCategory.label}</span>
                </div>
                <div className="text-3xl font-bold text-white">{bmi}</div>
                <div className="text-xs text-gray-500 mt-1">Cân nặng: {formData.weight}kg / Chiều cao: {formData.height}cm</div>
              </div>

              {/* Navigation */}
              <div className="space-y-2">
                <NavItem icon={<User size={18}/>} label="Thông tin cá nhân" active={activeSection === 'profile'} onClick={() => setActiveSection('profile')} />
                <NavItem icon={<Target size={18}/>} label="Mục tiêu" active={activeSection === 'goals'} onClick={() => setActiveSection('goals')} />
                <NavItem icon={<Award size={18}/>} label="Huy hiệu" active={activeSection === 'achievements'} onClick={() => setActiveSection('achievements')} />
                <NavItem icon={<Bell size={18}/>} label="Thông báo" active={activeSection === 'notifications'} onClick={() => setActiveSection('notifications')} />
                <NavItem icon={<Lock size={18}/>} label="Quyền riêng tư" active={activeSection === 'privacy'} onClick={() => setActiveSection('privacy')} />
                <NavItem icon={<Heart size={18}/>} label="Kết nối" active={activeSection === 'connections'} onClick={() => setActiveSection('connections')} />
              </div>

              {/* Logout */}
              <button className="w-full flex items-center gap-3 p-3 mt-6 rounded-xl text-red-400 hover:bg-red-500/10 transition-colors">
                <LogOut size={18} />
                <span>Đăng xuất</span>
              </button>
            </div>
          </div>

          {/* RIGHT COLUMN: Content */}
          <div className="lg:col-span-3">
            
            {/* Profile Section */}
            {activeSection === 'profile' && (
              <div className="space-y-6">
                <section className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-primary rounded-full"></span>
                    Thông tin cơ bản
                  </h3>

                  {profileLoading && (
                    <p className="mb-4 text-sm text-gray-400">Đang tải hồ sơ...</p>
                  )}
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <InputGroup label="Họ và tên" icon={<User size={18}/>} value={formData.name} onChange={(v) => handleInputChange('name', v)} disabled />
                    <InputGroup label="Ngày sinh" icon={<Calendar size={18}/>} type="date" value={formData.birthDate} onChange={(v) => handleInputChange('birthDate', v)} />
                    
                    <div className="space-y-2">
                      <label className="text-sm font-medium text-gray-400">Giới tính</label>
                      <div className="flex gap-4">
                        {['Nam', 'Nữ', 'Khác'].map(g => (
                          <GenderOption key={g} label={g} active={formData.gender === g} onClick={() => handleInputChange('gender', g)} />
                        ))}
                      </div>
                    </div>

                    <InputGroup label="Số điện thoại" icon={<Phone size={18}/>} value={formData.phone} onChange={(v) => handleInputChange('phone', v)} disabled />
                    <div className="md:col-span-2">
                      <InputGroup label="Email" icon={<Mail size={18}/>} value={formData.email} disabled />
                    </div>
                  </div>
                </section>

                <section className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-blue-500 rounded-full"></span>
                    Chỉ số cơ thể
                  </h3>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <InputGroup label="Chiều cao (cm)" icon={<Ruler size={18}/>} value={formData.height} onChange={(v) => handleInputChange('height', v)} error={errors.height} />
                    <InputGroup label="Cân nặng (kg)" icon={<Weight size={18}/>} value={formData.weight} onChange={(v) => handleInputChange('weight', v)} error={errors.weight} />
                    <div className="space-y-2">
                      <label className="text-sm font-medium text-gray-400">Mức độ vận động</label>
                      <select 
                        value={formData.activityLevel}
                        onChange={(e) => handleInputChange('activityLevel', e.target.value)}
                        className="w-full bg-dark-900 border border-dark-700 rounded-xl px-4 py-3 pl-10 text-white appearance-none focus:outline-none focus:border-primary"
                      >
                        {activityLevelOptions.map((opt) => (
                          <option key={opt.value} value={opt.value}>{opt.label}</option>
                        ))}
                      </select>
                      <Activity size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
                    </div>
                  </div>
                </section>

                <section className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-purple-500 rounded-full"></span>
                    Sở thích & Dị ứng
                  </h3>

                  <div className="space-y-6">
                    <div>
                      <label className="text-sm font-medium text-gray-400 mb-3 block">Chế độ ăn uống</label>
                      <div className="flex flex-wrap gap-3">
                        {['Low Carb', 'Keto', 'Vegan', 'Eat Clean', 'Intermittent Fasting'].map(tag => (
                          <Tag key={tag} label={tag} active={dietTags.includes(tag)} onClick={() => toggleTag(tag, dietTags, setDietTags)} />
                        ))}
                      </div>
                    </div>

                    <div>
                      <label className="text-sm font-medium text-gray-400 mb-3 block">Dị ứng / Cần tránh</label>
                      <div className="flex flex-wrap gap-3">
                        {['Hải sản', 'Đậu phộng', 'Gluten', 'Sữa (Lactose)', 'Trứng'].map(tag => (
                          <Tag key={tag} label={tag} active={allergyTags.includes(tag)} isWarning onClick={() => toggleTag(tag, allergyTags, setAllergyTags)} />
                        ))}
                      </div>
                    </div>
                  </div>
                </section>

                <div className="flex justify-end gap-4 pt-4">
                  <button className="flex items-center gap-2 px-6 py-3 rounded-xl font-bold text-gray-400 hover:text-white hover:bg-dark-700 transition-colors">
                    <X size={20}/> Hủy bỏ
                  </button>
                  <button onClick={handleSave} disabled={isSaving} className="flex items-center gap-2 px-8 py-3 rounded-xl font-bold bg-primary text-dark-900 hover:bg-green-400 shadow-lg shadow-green-900/20 transition-all disabled:opacity-50">
                    <Save size={20}/> {isSaving ? 'Đang lưu...' : 'Lưu thay đổi'}
                  </button>
                </div>

                {saveMessage && (
                  <div className="mt-4 p-4 bg-green-500/10 border border-green-500/20 rounded-xl text-green-500 text-center font-medium">
                    {saveMessage}
                  </div>
                )}
              </div>
            )}

            {/* Goals Section */}
            {activeSection === 'goals' && (
              <div className="space-y-6">
                <section className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-primary rounded-full"></span>
                    Mục tiêu hiện tại
                  </h3>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="space-y-2">
                      <label className="text-sm font-medium text-gray-400">Loại mục tiêu</label>
                      <select 
                        value={formData.goalType}
                        onChange={(e) => handleInputChange('goalType', e.target.value)}
                        className="w-full bg-dark-900 border border-dark-700 rounded-xl px-4 py-3 text-white focus:outline-none focus:border-primary"
                        disabled
                      >
                        <option>Giảm cân</option>
                        <option>Tăng cân</option>
                        <option>Giữ cân</option>
                        <option>Tăng cơ</option>
                      </select>
                    </div>
                    <InputGroup label="Cân nặng mục tiêu (kg)" icon={<Target size={18}/>} value={formData.goalWeight} onChange={(v) => handleInputChange('goalWeight', v)} />
                  </div>

                  {/* Progress */}
                  <div className="mt-8 p-6 bg-dark-900 rounded-xl">
                    <div className="flex justify-between items-center mb-4">
                      <span className="text-gray-400">Tiến độ giảm cân</span>
                      <span className="text-primary font-bold">{completedDistance.toFixed(1)}kg / {totalDistance.toFixed(1)}kg</span>
                    </div>
                    <div className="h-3 bg-dark-700 rounded-full mb-4">
                      <div className="h-full bg-primary rounded-full" style={{width: `${goalProgressPercent}%`}}></div>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-500">Bắt đầu: {startingWeight || '--'}kg</span>
                      <span className="text-green-400 flex items-center gap-1"><TrendingUp size={14}/> Còn {remainingWeight ? remainingWeight.toFixed(1) : '--'}kg</span>
                      <span className="text-gray-500">Mục tiêu: {targetWeight || '--'}kg</span>
                    </div>
                  </div>
                </section>

                <section className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                  <h3 className="text-lg font-bold mb-6">Mục tiêu dinh dưỡng hàng ngày</h3>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <GoalCard label="Calories" value={goalData?.daily_calorie_target || '--'} unit="kcal" color="bg-orange-500" />
                    <GoalCard label="Carbs" value={goalData?.carbs_target_g || '--'} unit="g" color="bg-blue-500" />
                    <GoalCard label="Protein" value={goalData?.protein_target_g || '--'} unit="g" color="bg-green-500" />
                    <GoalCard label="Fat" value={goalData?.fat_target_g || '--'} unit="g" color="bg-yellow-500" />
                  </div>
                </section>
              </div>
            )}

            {/* Achievements Section */}
            {activeSection === 'achievements' && (
              <div className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                  <span className="w-1 h-6 bg-yellow-500 rounded-full"></span>
                  Huy hiệu của bạn
                </h3>
                
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                  {achievements.map(achievement => (
                    <div 
                      key={achievement.id} 
                      className={`p-4 rounded-xl border ${achievement.earned ? 'bg-dark-900 border-yellow-500/30' : 'bg-dark-900/50 border-dark-700 opacity-50'}`}
                    >
                      <div className="text-3xl mb-2">{achievement.icon}</div>
                      <h4 className={`font-bold ${achievement.earned ? 'text-white' : 'text-gray-500'}`}>{achievement.name}</h4>
                      <p className="text-xs text-gray-400 mt-1">{achievement.desc}</p>
                      {achievement.earned && (
                        <div className="mt-2 flex items-center gap-1 text-yellow-400 text-xs">
                          <BadgeCheck size={12} /> Đã đạt
                        </div>
                      )}
                    </div>
                  ))}
                </div>

                <div className="mt-6 p-4 bg-primary/10 border border-primary/20 rounded-xl">
                  <div className="flex items-center gap-3">
                    <Award size={24} className="text-primary" />
                    <div>
                      <h4 className="font-bold text-primary">Tiến độ huy hiệu</h4>
                      <p className="text-sm text-gray-400">Bạn đã đạt 3/6 huy hiệu. Tiếp tục phát triển để mở khóa thêm!</p>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Notifications Section */}
            {activeSection === 'notifications' && (
              <div className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                  <span className="w-1 h-6 bg-blue-500 rounded-full"></span>
                  Cài đặt thông báo
                </h3>
                
                <div className="space-y-4">
                  <ToggleItem 
                    title="Nhắc nhở bữa ăn" 
                    desc="Thông báo khi đến giờ ăn"
                    checked={notifications.mealReminder}
                    onChange={() => toggleNotification('mealReminder')}
                  />
                  <ToggleItem 
                    title="Nhắc nhở uống nước" 
                    desc="Nhắc uống nước mỗi 2 giờ"
                    checked={notifications.waterReminder}
                    onChange={() => toggleNotification('waterReminder')}
                  />
                  <ToggleItem 
                    title="Báo cáo tuần" 
                    desc="Gửi tổng kết dinh dưỡng hàng tuần"
                    checked={notifications.weeklyReport}
                    onChange={() => toggleNotification('weeklyReport')}
                  />
                  <ToggleItem 
                    title="Thông báo huy hiệu" 
                    desc="Khi đạt được thành tựu mới"
                    checked={notifications.achievements}
                    onChange={() => toggleNotification('achievements')}
                  />
                  <ToggleItem 
                    title="Khuyến mãi" 
                    desc="Nhận tin về các ưu đãi mới"
                    checked={notifications.promotions}
                    onChange={() => toggleNotification('promotions')}
                  />
                </div>
              </div>
            )}

            {/* Privacy Section */}
            {activeSection === 'privacy' && (
              <div className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                  <span className="w-1 h-6 bg-purple-500 rounded-full"></span>
                  Cài đặt quyền riêng tư
                </h3>
                
                <div className="space-y-4">
                  <ToggleItem 
                    title="Hiển thị hồ sơ" 
                    desc="Cho phép người khác xem hồ sơ của bạn"
                    checked={privacy.profileVisible}
                    onChange={() => togglePrivacy('profileVisible')}
                  />
                  <ToggleItem 
                    title="Hiển thị cân nặng" 
                    desc="Hiển thị cân nặng trên trang cá nhân"
                    checked={privacy.showWeight}
                    onChange={() => togglePrivacy('showWeight')}
                  />
                  <ToggleItem 
                    title="Chế độ ăn công khai" 
                    desc="Cho phép xem các bữa ăn của bạn"
                    checked={privacy.showMeals}
                    onChange={() => togglePrivacy('showMeals')}
                  />
                  <ToggleItem 
                    title="Chia sẻ tiến độ" 
                    desc="Chia sẻ tiến độ lên mạng xã hội"
                    checked={privacy.shareProgress}
                    onChange={() => togglePrivacy('shareProgress')}
                  />
                </div>

                <div className="mt-8 pt-6 border-t border-dark-700">
                  <button className="flex items-center gap-2 text-red-400 hover:text-red-300">
                    <Lock size={16} /> Xóa tài khoản vĩnh viễn
                  </button>
                </div>
              </div>
            )}

            {/* Connections Section */}
            {activeSection === 'connections' && (
              <div className="space-y-6">
                <div className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                  <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                    <span className="w-1 h-6 bg-green-500 rounded-full"></span>
                    Kết nối mạng xã hội
                  </h3>
                  
                  <div className="space-y-4">
                    <SocialConnect name="Google" email="nguyenvana@gmail.com" connected icon={<img src="https://www.google.com/favicon.ico" className="w-5 h-5" alt="" />} />
                    <SocialConnect name="Apple" connected={false} icon={<span>🍎</span>} />
                    <SocialConnect name="Facebook" connected={false} icon={<Facebook size={20} />} />
                    <SocialConnect name="Instagram" connected={false} icon={<Instagram size={20} />} />
                  </div>
                </div>

                <div className="bg-dark-800 rounded-2xl p-6 border border-dark-700">
                  <h3 className="text-lg font-bold mb-6">Trợ giúp & Hỗ trợ</h3>
                  <div className="space-y-2">
                    <HelpLink label="Câu hỏi thường gặp" icon={<HelpCircle size={18} />} />
                    <HelpLink label="Liên hệ hỗ trợ" icon={<Mail size={18} />} />
                    <HelpLink label="Điều khoản sử dụng" icon={<ChevronRight size={18} />} />
                    <HelpLink label="Chính sách bảo mật" icon={<ChevronRight size={18} />} />
                  </div>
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
const NavItem = ({ icon, label, active, onClick }) => (
  <button 
    onClick={onClick}
    className={`w-full flex items-center justify-between p-3 rounded-xl transition-all ${
      active 
        ? 'bg-primary/10 text-primary font-bold border border-primary/20' 
        : 'text-gray-400 hover:bg-dark-700 hover:text-white'
    }`}
  >
    <div className="flex items-center gap-3">
      {icon}
      <span>{label}</span>
    </div>
    <ChevronRight size={16} className={active ? "text-primary" : "text-gray-600"} />
  </button>
);

const InputGroup = ({ label, icon, type = "text", value, onChange, disabled, error }) => (
  <div className="space-y-2">
    <label className="text-sm font-medium text-gray-400">{label}</label>
    <div className="relative group">
      <input 
        type={type} 
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled}
        className={`w-full bg-dark-900 border rounded-xl px-4 py-3 pl-10 text-white placeholder-gray-600 focus:outline-none transition-colors ${error ? 'border-red-500' : 'border-dark-700 focus:border-primary'}`}
      />
      <div className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500 group-focus-within:text-primary transition-colors">
        {icon}
      </div>
    </div>
    {error && <p className="text-red-500 text-xs">{error}</p>}
  </div>
);

const GenderOption = ({ label, active, onClick }) => (
  <button type="button" onClick={onClick} className={`flex-1 py-3 px-4 rounded-xl border transition-all ${active ? 'bg-primary/10 border-primary text-primary font-bold' : 'bg-dark-900 border-dark-700 text-gray-400 hover:border-gray-500'}`}>
    {label}
  </button>
);

const Tag = ({ label, active, isWarning, onClick }) => {
  const baseClass = "px-4 py-2 rounded-full text-sm font-medium border transition-all cursor-pointer select-none";
  const activeClass = active 
    ? (isWarning ? "bg-red-500/10 border-red-500 text-red-500" : "bg-primary/10 border-primary text-primary")
    : "bg-dark-900 border-dark-700 text-gray-400 hover:border-gray-500";
  return <div onClick={onClick} className={`${baseClass} ${activeClass}`}>{label}</div>;
};

const GoalCard = ({ label, value, unit, color }) => (
  <div className="bg-dark-900 rounded-xl p-4 text-center">
    <div className={`w-12 h-12 mx-auto mb-2 rounded-full ${color} flex items-center justify-center`}>
      <Target size={20} className="text-white" />
    </div>
    <div className="text-xl font-bold text-white">{value}</div>
    <div className="text-xs text-gray-400">{label} ({unit})</div>
  </div>
);

const ToggleItem = ({ title, desc, checked, onChange }) => (
  <div className="flex items-center justify-between p-4 bg-dark-900 rounded-xl">
    <div>
      <h4 className="font-medium text-white">{title}</h4>
      <p className="text-xs text-gray-400">{desc}</p>
    </div>
    <button 
      onClick={onChange}
      className={`relative w-12 h-6 rounded-full transition-colors ${checked ? 'bg-primary' : 'bg-dark-700'}`}
    >
      <div className={`absolute top-1 w-4 h-4 bg-white rounded-full transition-transform ${checked ? 'translate-x-7' : 'translate-x-1'}`}></div>
    </button>
  </div>
);

const SocialConnect = ({ name, email, connected, icon }) => (
  <div className="flex items-center justify-between p-4 bg-dark-900 rounded-xl">
    <div className="flex items-center gap-3">
      <div className="w-10 h-10 bg-dark-700 rounded-full flex items-center justify-center text-white">
        {icon}
      </div>
      <div>
        <h4 className="font-medium text-white">{name}</h4>
        {email && <p className="text-xs text-gray-400">{email}</p>}
      </div>
    </div>
    <button className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${connected ? 'bg-green-500/10 text-green-500' : 'bg-dark-700 text-gray-400 hover:bg-dark-600'}`}>
      {connected ? 'Đã kết nối' : 'Kết nối'}
    </button>
  </div>
);

const HelpLink = ({ label, icon }) => (
  <button className="w-full flex items-center justify-between p-3 rounded-xl text-gray-400 hover:bg-dark-700 hover:text-white transition-colors">
    <div className="flex items-center gap-3">
      {icon}
      <span>{label}</span>
    </div>
    <ChevronRight size={16} />
  </button>
);

export default ProfilePage;