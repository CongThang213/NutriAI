import React, { useState, useEffect } from 'react';
import {
  User,
  Mail,
  Calendar,
  Ruler,
  Weight,
  Activity,
  CheckCircle,
  AlertCircle,
  Save,
  RefreshCw,
  Sparkles,
} from 'lucide-react';
import PageTransition from '../components/PageTransition';
import { getMyProfileApi, updateMyProfileApi, getLatestWeightApi } from '../api/userApi';
import { getApiErrorMessage } from '../api/httpClient';
import { useAuth } from '../contexts/useAuth';

const genderOptions = [
  { value: 'male', label: 'Nam' },
  { value: 'female', label: 'Nữ' },
  { value: 'other', label: 'Khác' },
];

const activityOptions = [
  { value: 'sedentary', label: 'Ít vận động', detail: 'Chủ yếu ngồi làm việc, ít hoạt động thể chất' },
  { value: 'lightly_active', label: 'Vận động nhẹ', detail: 'Tập luyện nhẹ nhàng 1 - 3 ngày/tuần' },
  { value: 'moderately_active', label: 'Vận động vừa phải', detail: 'Tập thể dục đều đặn 3 - 5 ngày/tuần' },
  { value: 'very_active', label: 'Vận động nhiều', detail: 'Tập luyện chăm chỉ 6 - 7 ngày/tuần' },
  { value: 'extra_active', label: 'Cường độ cao', detail: 'Vận động viên hoặc tập nặng 2 buổi/ngày' },
];

const bmiCategoryConfig = {
  underweight: { label: 'Thiếu cân', color: 'text-amber-700 bg-amber-500/10 border-amber-500/30' },
  normal: { label: 'Bình thường', color: 'text-emerald-600 bg-emerald-500/10 border-emerald-500/30' },
  overweight: { label: 'Thừa cân', color: 'text-orange-700 bg-orange-500/10 border-orange-500/30' },
  obese: { label: 'Béo phì', color: 'text-rose-600 bg-rose-500/10 border-rose-500/30' },
};

const getInitials = (name) => {
  if (!name || typeof name !== 'string') return 'U';
  const parts = name.trim().split(/\s+/);
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
};

const ProfilePage = () => {
  const { user, refreshMe } = useAuth();

  // Data state
  const [profile, setProfile] = useState(null);
  const [latestWeight, setLatestWeight] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [retryTrigger, setRetryTrigger] = useState(0);

  // Form state
  const [formData, setFormData] = useState({
    date_of_birth: '',
    gender: 'male',
    height_cm: '',
    activity_level: 'moderately_active',
  });
  const [formErrors, setFormErrors] = useState({});
  const [isSaving, setIsSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState(null);
  const [saveError, setSaveError] = useState(null);

  // Load profile and latest weight
  useEffect(() => {
    let isMounted = true;

    const loadProfileData = async () => {
      setIsLoading(true);
      setError(null);

      try {
        const [profileResult, weightResult] = await Promise.allSettled([
          getMyProfileApi(),
          getLatestWeightApi(),
        ]);

        if (!isMounted) return;

        if (profileResult.status === 'fulfilled') {
          const prof = profileResult.value;
          setProfile(prof);
          setFormData({
            date_of_birth: prof?.date_of_birth || '',
            gender: prof?.gender || 'male',
            height_cm: prof?.height_cm != null ? String(prof.height_cm) : '',
            activity_level: prof?.activity_level || 'moderately_active',
          });
        } else {
          setError(getApiErrorMessage(profileResult.reason, 'Không thể tải thông tin hồ sơ.'));
        }

        if (weightResult.status === 'fulfilled') {
          setLatestWeight(weightResult.value);
        } else {
          setLatestWeight(null);
        }
      } catch (err) {
        if (!isMounted) return;
        setError(getApiErrorMessage(err, 'Lỗi kết nối máy chủ. Vui lòng thử lại.'));
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    loadProfileData();

    return () => {
      isMounted = false;
    };
  }, [retryTrigger]);

  // Form validation
  const validateForm = () => {
    const errors = {};
    const todayStr = new Date().toISOString().split('T')[0];

    if (formData.date_of_birth && formData.date_of_birth > todayStr) {
      errors.date_of_birth = 'Ngày sinh không thể nằm trong tương lai';
    }

    if (formData.height_cm) {
      const h = parseFloat(formData.height_cm);
      if (isNaN(h) || h < 50 || h > 300) {
        errors.height_cm = 'Chiều cao phải từ 50 đến 300 cm';
      }
    }

    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  // Submit profile updates
  const handleSaveProfile = async (e) => {
    e.preventDefault();
    if (!validateForm()) return;

    setIsSaving(true);
    setSaveError(null);
    setSaveMessage(null);

    const payload = {
      date_of_birth: formData.date_of_birth || null,
      gender: formData.gender || null,
      height_cm: formData.height_cm ? Number(formData.height_cm) : null,
      activity_level: formData.activity_level || null,
    };

    try {
      const updatedProfile = await updateMyProfileApi(payload);
      setProfile(updatedProfile);

      // Refresh auth user context
      if (typeof refreshMe === 'function') {
        refreshMe();
      }

      setSaveMessage('Đã cập nhật hồ sơ sức khỏe thành công.');
      setTimeout(() => setSaveMessage(null), 4000);
    } catch (err) {
      setSaveError(getApiErrorMessage(err, 'Không thể lưu hồ sơ. Vui lòng kiểm tra lại.'));
    } finally {
      setIsSaving(false);
    }
  };

  const displayName = user?.name || user?.full_name || 'Người dùng';
  const displayEmail = user?.email || '—';
  const initials = getInitials(displayName);

  const bmiValue = profile?.bmi != null ? Number(profile.bmi).toFixed(1) : null;
  const bmiCategoryInfo = profile?.bmi_category ? bmiCategoryConfig[profile.bmi_category] : null;

  return (
    <PageTransition>
      <div className="space-y-8 animate-fadeIn max-w-5xl mx-auto">
        {/* Header */}
        <div className="p-6 sm:p-8 bg-white/90 border border-slate-200/90 rounded-3xl backdrop-blur-sm shadow-xl">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
            <div className="space-y-2">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-600 border border-emerald-500/20">
                <User size={14} />
                <span>Hồ sơ Cá nhân &amp; Sức khỏe</span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                Hồ sơ Sức khỏe
              </h1>
              <p className="text-sm text-slate-500 max-w-2xl leading-relaxed">
                Quản lý các chỉ số thể chất và thói quen vận động để hệ thống tự động tính toán nhu cầu calo và mục tiêu dinh dưỡng chính xác.
              </p>
            </div>

            <div className="flex items-center gap-2 p-3 bg-slate-50/60 rounded-2xl border border-slate-200 text-xs text-slate-500 self-start md:self-center">
              <Sparkles size={16} className="text-emerald-600 flex-shrink-0" />
              <span>Chỉ số BMR &amp; TDEE tự động cập nhật theo hồ sơ</span>
            </div>
          </div>
        </div>

        {/* Global Feedback Notifications */}
        {saveMessage && (
          <div className="p-4 bg-emerald-500/15 border border-emerald-500/30 rounded-2xl flex items-center gap-3 text-sm text-emerald-600 animate-fadeIn">
            <CheckCircle size={18} className="flex-shrink-0 text-emerald-600" />
            <span>{saveMessage}</span>
          </div>
        )}

        {error && (
          <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-2xl flex items-center justify-between gap-4 text-sm text-red-600">
            <div className="flex items-center gap-2">
              <AlertCircle size={18} className="flex-shrink-0" />
              <span>{error}</span>
            </div>
            <button
              type="button"
              onClick={() => setRetryTrigger((prev) => prev + 1)}
              className="px-3 py-1 bg-red-500/20 hover:bg-red-500/30 rounded-lg text-xs font-semibold text-red-600 transition-colors"
            >
              Thử lại
            </button>
          </div>
        )}

        {/* Loading State */}
        {isLoading && (
          <div className="p-8 bg-white border border-slate-200 rounded-3xl animate-pulse space-y-6">
            <div className="flex items-center gap-4">
              <div className="w-16 h-16 rounded-2xl bg-slate-100" />
              <div className="space-y-2">
                <div className="h-5 bg-slate-100 rounded w-48" />
                <div className="h-4 bg-slate-100/60 rounded w-36" />
              </div>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <div className="h-24 bg-slate-100/60 rounded-2xl" />
              <div className="h-24 bg-slate-100/60 rounded-2xl" />
              <div className="h-24 bg-slate-100/60 rounded-2xl" />
              <div className="h-24 bg-slate-100/60 rounded-2xl" />
            </div>
          </div>
        )}

        {/* Main Content */}
        {!isLoading && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Left Column: Account Information & Health Summary Cards */}
            <div className="lg:col-span-1 space-y-6">
              {/* Account Card */}
              <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-5 shadow-xl">
                <div className="flex items-center gap-4">
                  <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-emerald-500/20 to-emerald-600/10 border border-emerald-500/30 text-emerald-600 font-bold text-xl flex items-center justify-center flex-shrink-0 shadow-inner">
                    {initials}
                  </div>
                  <div className="min-w-0">
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-600 border border-emerald-500/30 inline-block mb-1">
                      Tài khoản cá nhân
                    </span>
                    <h2 className="text-base font-bold text-slate-800 truncate">
                      {displayName}
                    </h2>
                    <p className="text-xs text-slate-500 truncate flex items-center gap-1 mt-0.5">
                      <Mail size={12} className="text-slate-500" />
                      <span>{displayEmail}</span>
                    </p>
                  </div>
                </div>

                <div className="pt-4 border-t border-slate-200 text-xs text-slate-500">
                  <span>Họ tên và email được bảo mật và liên kết với tài khoản đăng nhập.</span>
                </div>
              </div>

              {/* Health Metrics Summary */}
              <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-4 shadow-xl">
                <h3 className="text-sm font-bold text-slate-800 flex items-center gap-2">
                  <Activity size={16} className="text-emerald-600" />
                  <span>Tổng quan thể trạng</span>
                </h3>

                <div className="grid grid-cols-2 gap-3">
                  {/* Age */}
                  <div className="p-3.5 bg-slate-50 border border-slate-200/90 rounded-2xl">
                    <span className="text-[11px] text-slate-500 block mb-1">Tuổi tác</span>
                    <span className="text-lg font-bold text-slate-800">
                      {profile?.age != null ? `${profile.age}` : '—'}
                    </span>
                    {profile?.age != null && <span className="text-xs text-slate-500 ml-1">tuổi</span>}
                  </div>

                  {/* Height */}
                  <div className="p-3.5 bg-slate-50 border border-slate-200/90 rounded-2xl">
                    <span className="text-[11px] text-slate-500 block mb-1">Chiều cao</span>
                    <span className="text-lg font-bold text-slate-800">
                      {profile?.height_cm != null ? `${profile.height_cm}` : '—'}
                    </span>
                    {profile?.height_cm != null && <span className="text-xs text-slate-500 ml-1">cm</span>}
                  </div>

                  {/* Latest Weight */}
                  <div className="p-3.5 bg-slate-50 border border-slate-200/90 rounded-2xl">
                    <span className="text-[11px] text-slate-500 block mb-1">Cân nặng gần nhất</span>
                    <span className="text-lg font-bold text-emerald-600">
                      {latestWeight?.weight_kg != null ? `${latestWeight.weight_kg}` : '—'}
                    </span>
                    {latestWeight?.weight_kg != null && <span className="text-xs text-slate-500 ml-1">kg</span>}
                  </div>

                  {/* BMI */}
                  <div className="p-3.5 bg-slate-50 border border-slate-200/90 rounded-2xl">
                    <span className="text-[11px] text-slate-500 block mb-1">Chỉ số BMI</span>
                    <span className="text-lg font-bold text-slate-800">
                      {bmiValue || '—'}
                    </span>
                  </div>
                </div>

                {/* BMI Category Badge */}
                {bmiCategoryInfo && (
                  <div className={`p-3 rounded-2xl border text-xs flex items-center justify-between ${bmiCategoryInfo.color}`}>
                    <span className="font-semibold">Phân loại BMI:</span>
                    <span className="font-bold">{bmiCategoryInfo.label}</span>
                  </div>
                )}

                {!bmiValue && (
                  <p className="text-[11px] text-slate-500 italic">
                    Chỉ số BMI sẽ tự động được tính khi có đủ chiều cao và bản ghi cân nặng.
                  </p>
                )}
              </div>
            </div>

            {/* Right Column: Editable Profile Form */}
            <div className="lg:col-span-2">
              <div className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl space-y-6 shadow-xl">
                <div className="pb-4 border-b border-slate-200 space-y-1">
                  <h3 className="text-lg font-bold text-slate-800">
                    Thông tin thể chất &amp; Vận động
                  </h3>
                  <p className="text-xs text-slate-500">
                    Cập nhật chính xác để thuật toán BMR/TDEE phân bổ calo tối ưu nhất cho bạn
                  </p>
                </div>

                {saveError && (
                  <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-2xl flex items-center gap-2 text-xs text-red-600">
                    <AlertCircle size={16} className="flex-shrink-0" />
                    <span>{saveError}</span>
                  </div>
                )}

                <form onSubmit={handleSaveProfile} className="space-y-6">
                  {/* Date of Birth & Gender Grid */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    {/* Date of Birth */}
                    <div className="space-y-1.5">
                      <label htmlFor="date_of_birth" className="text-xs font-semibold text-slate-600 flex items-center gap-1.5">
                        <Calendar size={14} className="text-emerald-600" />
                        <span>Ngày sinh</span>
                      </label>
                      <input
                        id="date_of_birth"
                        type="date"
                        max={new Date().toISOString().split('T')[0]}
                        value={formData.date_of_birth}
                        onChange={(e) => {
                          setFormData((prev) => ({ ...prev, date_of_birth: e.target.value }));
                          if (formErrors.date_of_birth) setFormErrors((prev) => ({ ...prev, date_of_birth: '' }));
                        }}
                        className={`w-full px-4 py-2.5 bg-slate-50 border rounded-2xl text-sm text-slate-800 focus:outline-none focus:ring-1 transition-colors ${
                          formErrors.date_of_birth
                            ? 'border-rose-500 focus:ring-rose-500'
                            : 'border-slate-200 focus:border-emerald-500 focus:ring-emerald-500'
                        }`}
                      />
                      {formErrors.date_of_birth && (
                        <p className="text-[11px] text-rose-600">{formErrors.date_of_birth}</p>
                      )}
                    </div>

                    {/* Gender Selector */}
                    <div className="space-y-1.5">
                      <label className="text-xs font-semibold text-slate-600 block">
                        Giới tính sinh học
                      </label>
                      <div className="grid grid-cols-3 gap-2">
                        {genderOptions.map((g) => (
                          <button
                            key={g.value}
                            type="button"
                            onClick={() => setFormData((prev) => ({ ...prev, gender: g.value }))}
                            className={`py-2.5 px-3 rounded-xl text-xs font-semibold border transition-all text-center ${
                              formData.gender === g.value
                                ? 'bg-emerald-500/20 text-emerald-600 border-emerald-500/40'
                                : 'bg-slate-50 border-slate-200 text-slate-500 hover:text-slate-900 hover:border-slate-200'
                            }`}
                          >
                            {g.label}
                          </button>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Height Input */}
                  <div className="space-y-1.5">
                    <label htmlFor="height_cm" className="text-xs font-semibold text-slate-600 flex items-center gap-1.5">
                      <Ruler size={14} className="text-emerald-600" />
                      <span>Chiều cao (cm)</span>
                    </label>
                    <div className="relative">
                      <input
                        id="height_cm"
                        type="number"
                        step="0.5"
                        min="50"
                        max="300"
                        placeholder="ví dụ: 170"
                        value={formData.height_cm}
                        onChange={(e) => {
                          setFormData((prev) => ({ ...prev, height_cm: e.target.value }));
                          if (formErrors.height_cm) setFormErrors((prev) => ({ ...prev, height_cm: '' }));
                        }}
                        className={`w-full px-4 pr-12 py-2.5 bg-slate-50 border rounded-2xl text-sm text-slate-800 focus:outline-none focus:ring-1 transition-colors ${
                          formErrors.height_cm
                            ? 'border-rose-500 focus:ring-rose-500'
                            : 'border-slate-200 focus:border-emerald-500 focus:ring-emerald-500'
                        }`}
                      />
                      <span className="absolute right-4 top-1/2 -translate-y-1/2 text-xs font-bold text-slate-500">
                        cm
                      </span>
                    </div>
                    {formErrors.height_cm && (
                      <p className="text-[11px] text-rose-600">{formErrors.height_cm}</p>
                    )}
                  </div>

                  {/* Activity Level Selector */}
                  <div className="space-y-2">
                    <label className="text-xs font-semibold text-slate-600 flex items-center gap-1.5">
                      <Activity size={14} className="text-emerald-600" />
                      <span>Mức độ hoạt động thể chất</span>
                    </label>
                    <div className="space-y-2">
                      {activityOptions.map((act) => {
                        const isSelected = formData.activity_level === act.value;
                        return (
                          <button
                            key={act.value}
                            type="button"
                            onClick={() => setFormData((prev) => ({ ...prev, activity_level: act.value }))}
                            className={`w-full p-3.5 rounded-2xl border text-left flex items-start justify-between gap-3 transition-all ${
                              isSelected
                                ? 'bg-emerald-500/10 border-emerald-500/50 ring-1 ring-emerald-500/30'
                                : 'bg-slate-50 border-slate-200 hover:border-slate-200'
                            }`}
                          >
                            <div className="space-y-0.5">
                              <span className={`text-xs font-bold block ${isSelected ? 'text-emerald-600' : 'text-slate-800'}`}>
                                {act.label}
                              </span>
                              <p className="text-[11px] text-slate-500 leading-relaxed">
                                {act.detail}
                              </p>
                            </div>
                            <div className={`w-4 h-4 rounded-full border mt-0.5 flex items-center justify-center flex-shrink-0 ${
                              isSelected ? 'border-emerald-400 bg-emerald-400' : 'border-slate-300'
                            }`}>
                              {isSelected && <div className="w-1.5 h-1.5 rounded-full bg-slate-50" />}
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  {/* Save Button */}
                  <div className="pt-4 border-t border-slate-200 flex items-center justify-end">
                    <button
                      type="submit"
                      disabled={isSaving}
                      className="px-6 py-2.5 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-50 text-white rounded-2xl text-xs font-bold transition-all shadow-md shadow-emerald-500/20 flex items-center gap-2"
                    >
                      {isSaving ? (
                        <RefreshCw size={14} className="animate-spin" />
                      ) : (
                        <Save size={14} />
                      )}
                      <span>{isSaving ? 'Đang lưu...' : 'Lưu hồ sơ sức khỏe'}</span>
                    </button>
                  </div>
                </form>
              </div>
            </div>
          </div>
        )}
      </div>
    </PageTransition>
  );
};

export default ProfilePage;