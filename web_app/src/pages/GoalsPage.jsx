import React, { useState, useEffect } from 'react';
import {
  Target,
  Flame,
  TrendingUp,
  Scale,
  Heart,
  Calendar,
  AlertCircle,
  AlertTriangle,
  CheckCircle,
  Edit2,
  Trash2,
  Plus,
  ArrowRight,
  RefreshCw,
  Sparkles,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import PageTransition from '../components/PageTransition';
import {
  getActiveGoalApi,
  createGoalApi,
  updateGoalApi,
  deleteGoalApi,
  getMyProfileApi,
} from '../api/userApi';
import { getApiErrorMessage } from '../api/httpClient';
import { useAuth } from '../contexts/useAuth';

const goalTypeConfig = {
  weight_loss: {
    label: 'Giảm cân',
    description: 'Thâm hụt calo an toàn (~0.5kg/tuần), giảm mỡ và duy trì cơ bắp',
    icon: Flame,
    badgeColor: 'text-amber-700 bg-amber-500/15 border-amber-500/30',
    iconBg: 'bg-amber-500/10 text-amber-700',
    activeBorder: 'border-amber-500/80 bg-amber-500/5',
  },
  weight_gain: {
    label: 'Tăng cân',
    description: 'Thặng dư calo lành mạnh, hỗ trợ tăng cân và phát triển cơ bắp',
    icon: TrendingUp,
    badgeColor: 'text-emerald-600 bg-emerald-500/15 border-emerald-500/30',
    iconBg: 'bg-emerald-500/10 text-emerald-600',
    activeBorder: 'border-emerald-500/80 bg-emerald-500/5',
  },
  maintain: {
    label: 'Duy trì cân nặng',
    description: 'Cân bằng calo nạp vào và tiêu hao (TDEE) để giữ mức cân lý tưởng',
    icon: Scale,
    badgeColor: 'text-blue-600 bg-blue-500/15 border-blue-500/30',
    iconBg: 'bg-blue-500/10 text-blue-600',
    activeBorder: 'border-blue-500/80 bg-blue-500/5',
  },
  healthy_lifestyle: {
    label: 'Sống khỏe',
    description: 'Chế độ ăn uống cân đối, giàu dưỡng chất và lối sống lành mạnh',
    icon: Heart,
    badgeColor: 'text-purple-600 bg-purple-500/15 border-purple-500/30',
    iconBg: 'bg-purple-500/10 text-purple-600',
    activeBorder: 'border-purple-500/80 bg-purple-500/5',
  },
};

const GoalsPage = () => {
  const { refreshMe } = useAuth();

  // Data state
  const [activeGoal, setActiveGoal] = useState(null);
  const [profile, setProfile] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [retryTrigger, setRetryTrigger] = useState(0);

  // Form mode state
  const [isFormMode, setIsFormMode] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    goal_type: 'weight_loss',
    current_weight_kg: '',
    target_weight_kg: '',
    target_date: '',
  });
  const [formErrors, setFormErrors] = useState({});
  const [isSaving, setIsSaving] = useState(false);
  const [saveError, setSaveError] = useState(null);
  const [successMessage, setSuccessMessage] = useState(null);

  // Deletion state
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  // Load active goal and user profile
  useEffect(() => {
    let isMounted = true;

    const loadData = async () => {
      setIsLoading(true);
      setError(null);

      try {
        const [goalResult, profileResult] = await Promise.allSettled([
          getActiveGoalApi(),
          getMyProfileApi(),
        ]);

        if (!isMounted) return;

        // 404 on getActiveGoalApi is standard when user has no active goal
        if (goalResult.status === 'fulfilled') {
          setActiveGoal(goalResult.value);
        } else {
          // If error is 404, clean empty state
          setActiveGoal(null);
          if (goalResult.reason?.response?.status !== 404) {
            setError(getApiErrorMessage(goalResult.reason, 'Không thể tải mục tiêu dinh dưỡng.'));
          }
        }

        if (profileResult.status === 'fulfilled') {
          setProfile(profileResult.value);
        }
      } catch (err) {
        if (!isMounted) return;
        setError(getApiErrorMessage(err, 'Lỗi kết nối hệ thống. Vui lòng thử lại.'));
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    loadData();

    return () => {
      isMounted = false;
    };
  }, [retryTrigger]);

  const hasProfilePrerequisites = Boolean(profile?.height_cm && profile?.date_of_birth);

  // Switch to creation mode
  const handleOpenCreateForm = () => {
    setIsEditing(false);
    setFormData({
      goal_type: 'weight_loss',
      current_weight_kg: '',
      target_weight_kg: '',
      target_date: '',
    });
    setFormErrors({});
    setSaveError(null);
    setIsFormMode(true);
  };

  // Switch to edit mode
  const handleOpenEditForm = () => {
    if (!activeGoal) return;
    setIsEditing(true);
    setFormData({
      goal_type: activeGoal.goal_type || 'weight_loss',
      current_weight_kg: activeGoal.current_weight_kg != null ? String(activeGoal.current_weight_kg) : '',
      target_weight_kg: activeGoal.target_weight_kg != null ? String(activeGoal.target_weight_kg) : '',
      target_date: activeGoal.target_date || '',
    });
    setFormErrors({});
    setSaveError(null);
    setIsFormMode(true);
  };

  // Cancel form
  const handleCancelForm = () => {
    setIsFormMode(false);
    setIsEditing(false);
    setFormErrors({});
    setSaveError(null);
  };

  // Validate form fields matching backend constraints
  const validateForm = () => {
    const errors = {};
    const current = parseFloat(formData.current_weight_kg);
    const target = formData.target_weight_kg ? parseFloat(formData.target_weight_kg) : null;
    const todayStr = new Date().toISOString().split('T')[0];

    if (!formData.current_weight_kg || isNaN(current) || current <= 0 || current > 300) {
      errors.current_weight_kg = 'Cân nặng hiện tại phải từ 1 đến 300 kg';
    }

    if (formData.goal_type === 'weight_loss' || formData.goal_type === 'weight_gain') {
      if (!formData.target_weight_kg || isNaN(target) || target <= 0 || target > 300) {
        errors.target_weight_kg = 'Vui lòng nhập cân nặng mục tiêu hợp lệ (1-300 kg)';
      } else if (formData.goal_type === 'weight_loss' && target >= current) {
        errors.target_weight_kg = 'Mục tiêu giảm cân yêu cầu cân nặng đích phải nhỏ hơn cân nặng hiện tại';
      } else if (formData.goal_type === 'weight_gain' && target <= current) {
        errors.target_weight_kg = 'Mục tiêu tăng cân yêu cầu cân nặng đích phải lớn hơn cân nặng hiện tại';
      }

      if (!formData.target_date) {
        errors.target_date = 'Vui lòng chọn ngày hoàn thành mục tiêu';
      } else if (formData.target_date <= todayStr) {
        errors.target_date = 'Ngày hoàn thành mục tiêu phải ở tương lai';
      }
    } else {
      // maintain or healthy_lifestyle
      if (target !== null && !isNaN(target)) {
        if (Math.abs(current - target) > 5) {
          errors.target_weight_kg = 'Với mục tiêu duy trì/sống khỏe, cân nặng mục tiêu không nên chênh lệch quá 5kg';
        }
      }
      if (formData.target_date && formData.target_date <= todayStr) {
        errors.target_date = 'Nếu chọn ngày, ngày mục tiêu phải ở tương lai';
      }
    }

    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  // Submit Goal Create or Edit
  const handleSubmitGoal = async (e) => {
    e.preventDefault();
    if (!validateForm()) return;

    if (!hasProfilePrerequisites) {
      setSaveError(
        'Hồ sơ của bạn chưa đủ chiều cao và ngày sinh. Backend cần thông tin này để tự động tính toán calo và macro. Vui lòng cập nhật hồ sơ trước.'
      );
      return;
    }

    setIsSaving(true);
    setSaveError(null);

    const payload = {
      goal_type: formData.goal_type,
      current_weight_kg: Number(formData.current_weight_kg),
      target_weight_kg: formData.target_weight_kg ? Number(formData.target_weight_kg) : null,
      target_date: formData.target_date || null,
      health_conditions: [],
      food_allergies: [],
      dietary_preferences: [],
    };

    try {
      let savedGoal;
      if (isEditing && activeGoal?.goal_id) {
        savedGoal = await updateGoalApi(activeGoal.goal_id, payload);
        setSuccessMessage('Đã cập nhật mục tiêu dinh dưỡng thành công!');
      } else {
        savedGoal = await createGoalApi(payload);
        setSuccessMessage('Đã thiết lập mục tiêu dinh dưỡng mới thành công!');
      }

      setActiveGoal(savedGoal);
      setIsFormMode(false);
      setIsEditing(false);
      if (typeof refreshMe === 'function') {
        refreshMe();
      }

      setTimeout(() => setSuccessMessage(null), 4000);
    } catch (err) {
      setSaveError(getApiErrorMessage(err, 'Không thể lưu mục tiêu. Vui lòng kiểm tra lại.'));
    } finally {
      setIsSaving(false);
    }
  };

  // Delete / Deactivate Goal
  const handleDeleteGoal = async () => {
    if (!activeGoal?.goal_id || isDeleting) return;

    setIsDeleting(true);
    try {
      await deleteGoalApi(activeGoal.goal_id);
      setActiveGoal(null);
      setShowDeleteConfirm(false);
      setSuccessMessage('Đã hủy mục tiêu dinh dưỡng.');
      if (typeof refreshMe === 'function') {
        refreshMe();
      }
      setTimeout(() => setSuccessMessage(null), 4000);
    } catch (err) {
      setError(getApiErrorMessage(err, 'Không thể hủy mục tiêu. Vui lòng thử lại.'));
    } finally {
      setIsDeleting(false);
    }
  };

  // Macro distribution calculations for active goal
  const calories = activeGoal?.daily_calorie_target ? Number(activeGoal.daily_calorie_target) : 0;
  const proteinG = activeGoal?.protein_target_g ? Number(activeGoal.protein_target_g) : 0;
  const carbsG = activeGoal?.carbs_target_g ? Number(activeGoal.carbs_target_g) : 0;
  const fatG = activeGoal?.fat_target_g ? Number(activeGoal.fat_target_g) : 0;

  const totalMacroCalories = (proteinG * 4) + (carbsG * 4) + (fatG * 9);
  const proteinPct = totalMacroCalories > 0 ? Math.round(((proteinG * 4) / totalMacroCalories) * 100) : 0;
  const carbsPct = totalMacroCalories > 0 ? Math.round(((carbsG * 4) / totalMacroCalories) * 100) : 0;
  const fatPct = totalMacroCalories > 0 ? Math.max(0, 100 - proteinPct - carbsPct) : 0;

  const activeGoalTypeInfo = activeGoal?.goal_type ? goalTypeConfig[activeGoal.goal_type] : null;
  const GoalIcon = activeGoalTypeInfo?.icon || Target;

  return (
    <PageTransition>
      <div className="space-y-8 animate-fadeIn max-w-5xl mx-auto">
        {/* Header Banner */}
        <div className="p-6 sm:p-8 bg-white/90 border border-slate-200/90 rounded-3xl backdrop-blur-sm shadow-xl">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
            <div className="space-y-2">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-600 border border-emerald-500/20">
                <Target size={14} />
                <span>Mục tiêu Dinh dưỡng & Cân nặng</span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                Mục tiêu của Bạn
              </h1>
              <p className="text-sm text-slate-500 max-w-2xl leading-relaxed">
                Thiết lập định hướng sức khỏe để hệ thống tự động tính toán nhu cầu calo mỗi ngày và tỷ lệ đa lượng chuẩn xác.
              </p>
            </div>

            {activeGoal && !isFormMode && (
              <button
                type="button"
                onClick={handleOpenEditForm}
                className="inline-flex items-center gap-2 px-4 py-2.5 bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-600 border border-emerald-500/30 rounded-2xl text-xs font-bold transition-colors self-start md:self-center"
              >
                <Edit2 size={14} />
                <span>Chỉnh sửa mục tiêu</span>
              </button>
            )}
          </div>
        </div>

        {/* Global Notifications */}
        {successMessage && (
          <div className="p-4 bg-emerald-500/15 border border-emerald-500/30 rounded-2xl flex items-center gap-3 text-sm text-emerald-600 animate-fadeIn">
            <CheckCircle size={18} className="flex-shrink-0 text-emerald-600" />
            <span>{successMessage}</span>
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

        {/* Profile Prerequisite Warning Banner */}
        {!hasProfilePrerequisites && !isLoading && (
          <div className="p-5 bg-amber-500/10 border border-amber-500/30 rounded-3xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 text-amber-700">
            <div className="flex items-start gap-3">
              <AlertTriangle size={20} className="flex-shrink-0 mt-0.5 text-amber-700" />
              <div className="space-y-1 text-xs">
                <span className="font-bold text-sm block text-amber-200">
                  Hồ sơ sức khỏe chưa đầy đủ
                </span>
                <p className="text-slate-600 leading-relaxed">
                  Backend cần thông tin <strong>Chiều cao</strong> và <strong>Ngày sinh</strong> trong hồ sơ của bạn để tự động tính toán nhu cầu calo theo công thức BMR &amp; TDEE.
                </p>
              </div>
            </div>
            <Link
              to="/profile"
              className="inline-flex items-center gap-1.5 px-4 py-2 bg-amber-500 hover:bg-amber-600 text-dark-900 rounded-xl text-xs font-bold transition-colors flex-shrink-0"
            >
              <span>Cập nhật Hồ sơ</span>
              <ArrowRight size={14} />
            </Link>
          </div>
        )}

        {/* Loading State */}
        {isLoading && (
          <div className="p-8 bg-white border border-slate-200 rounded-3xl animate-pulse space-y-6">
            <div className="h-6 w-48 bg-slate-100 rounded-lg" />
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="h-28 bg-slate-100/60 rounded-2xl" />
              <div className="h-28 bg-slate-100/60 rounded-2xl" />
              <div className="h-28 bg-slate-100/60 rounded-2xl" />
            </div>
          </div>
        )}

        {/* Form Mode (Create or Edit) */}
        {!isLoading && isFormMode && (
          <div className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl space-y-6 shadow-xl">
            <div className="flex items-center justify-between pb-4 border-b border-slate-200">
              <div className="space-y-1">
                <h2 className="text-lg font-bold text-slate-800">
                  {isEditing ? 'Chỉnh sửa Mục tiêu Dinh dưỡng' : 'Thiết lập Mục tiêu Mới'}
                </h2>
                <p className="text-xs text-slate-500">
                  Hệ thống sẽ tự động tính toán mức calo và phân bổ macro dựa trên mục tiêu này
                </p>
              </div>
              <button
                type="button"
                onClick={handleCancelForm}
                className="text-xs text-slate-500 hover:text-slate-900 transition-colors"
              >
                Hủy bỏ
              </button>
            </div>

            {saveError && (
              <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-2xl flex items-center gap-2 text-xs text-red-600">
                <AlertCircle size={16} className="flex-shrink-0" />
                <span>{saveError}</span>
              </div>
            )}

            <form onSubmit={handleSubmitGoal} className="space-y-6">
              {/* Goal Type Selector Cards */}
              <div className="space-y-2">
                <label className="text-xs font-semibold text-slate-600 block">
                  Chọn loại mục tiêu:
                </label>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {Object.entries(goalTypeConfig).map(([key, cfg]) => {
                    const IconComponent = cfg.icon;
                    const isSelected = formData.goal_type === key;

                    return (
                      <button
                        key={key}
                        type="button"
                        onClick={() => {
                          setFormData((prev) => ({ ...prev, goal_type: key }));
                          setFormErrors((prev) => ({ ...prev, target_weight_kg: '', target_date: '' }));
                        }}
                        className={`p-4 rounded-2xl border text-left flex items-start gap-3.5 transition-all ${
                          isSelected
                            ? `${cfg.activeBorder} ring-1 ring-emerald-500/40`
                            : 'bg-slate-50 border-slate-200 hover:border-slate-200'
                        }`}
                      >
                        <div className={`p-2.5 rounded-xl ${cfg.iconBg} flex-shrink-0 mt-0.5`}>
                          <IconComponent size={20} />
                        </div>
                        <div className="space-y-1 min-w-0">
                          <span className="text-sm font-bold text-slate-800 block">
                            {cfg.label}
                          </span>
                          <p className="text-xs text-slate-500 leading-relaxed">
                            {cfg.description}
                          </p>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Weight & Date Inputs */}
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {/* Current Weight */}
                <div className="space-y-1.5">
                  <label htmlFor="current_weight_kg" className="text-xs font-semibold text-slate-600 block">
                    Cân nặng hiện tại (kg) <span className="text-rose-600">*</span>
                  </label>
                  <input
                    id="current_weight_kg"
                    type="number"
                    step="0.1"
                    min="1"
                    max="300"
                    placeholder="ví dụ: 70"
                    value={formData.current_weight_kg}
                    onChange={(e) => {
                      setFormData((prev) => ({ ...prev, current_weight_kg: e.target.value }));
                      if (formErrors.current_weight_kg) setFormErrors((prev) => ({ ...prev, current_weight_kg: '' }));
                    }}
                    className={`w-full px-4 py-2.5 bg-slate-50 border rounded-2xl text-sm text-slate-800 focus:outline-none focus:ring-1 transition-colors ${
                      formErrors.current_weight_kg
                        ? 'border-rose-500 focus:ring-rose-500'
                        : 'border-slate-200 focus:border-emerald-500 focus:ring-emerald-500'
                    }`}
                  />
                  {formErrors.current_weight_kg && (
                    <p className="text-[11px] text-rose-600">{formErrors.current_weight_kg}</p>
                  )}
                </div>

                {/* Target Weight */}
                <div className="space-y-1.5">
                  <label htmlFor="target_weight_kg" className="text-xs font-semibold text-slate-600 block">
                    Cân nặng mục tiêu (kg)
                    {(formData.goal_type === 'weight_loss' || formData.goal_type === 'weight_gain') && (
                      <span className="text-rose-600"> *</span>
                    )}
                  </label>
                  <input
                    id="target_weight_kg"
                    type="number"
                    step="0.1"
                    min="1"
                    max="300"
                    placeholder={
                      formData.goal_type === 'weight_loss'
                        ? 'ví dụ: 65'
                        : formData.goal_type === 'weight_gain'
                        ? 'ví dụ: 75'
                        : 'không bắt buộc'
                    }
                    value={formData.target_weight_kg}
                    onChange={(e) => {
                      setFormData((prev) => ({ ...prev, target_weight_kg: e.target.value }));
                      if (formErrors.target_weight_kg) setFormErrors((prev) => ({ ...prev, target_weight_kg: '' }));
                    }}
                    className={`w-full px-4 py-2.5 bg-slate-50 border rounded-2xl text-sm text-slate-800 focus:outline-none focus:ring-1 transition-colors ${
                      formErrors.target_weight_kg
                        ? 'border-rose-500 focus:ring-rose-500'
                        : 'border-slate-200 focus:border-emerald-500 focus:ring-emerald-500'
                    }`}
                  />
                  {formErrors.target_weight_kg && (
                    <p className="text-[11px] text-rose-600">{formErrors.target_weight_kg}</p>
                  )}
                </div>

                {/* Target Date */}
                <div className="space-y-1.5">
                  <label htmlFor="target_date" className="text-xs font-semibold text-slate-600 block">
                    Ngày hoàn thành mục tiêu
                    {(formData.goal_type === 'weight_loss' || formData.goal_type === 'weight_gain') && (
                      <span className="text-rose-600"> *</span>
                    )}
                  </label>
                  <input
                    id="target_date"
                    type="date"
                    min={new Date(Date.now() + 86400000).toISOString().split('T')[0]}
                    value={formData.target_date}
                    onChange={(e) => {
                      setFormData((prev) => ({ ...prev, target_date: e.target.value }));
                      if (formErrors.target_date) setFormErrors((prev) => ({ ...prev, target_date: '' }));
                    }}
                    className={`w-full px-4 py-2.5 bg-slate-50 border rounded-2xl text-sm text-slate-800 focus:outline-none focus:ring-1 transition-colors ${
                      formErrors.target_date
                        ? 'border-rose-500 focus:ring-rose-500'
                        : 'border-slate-200 focus:border-emerald-500 focus:ring-emerald-500'
                    }`}
                  />
                  {formErrors.target_date && (
                    <p className="text-[11px] text-rose-600">{formErrors.target_date}</p>
                  )}
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-3 pt-4 border-t border-slate-200">
                <button
                  type="submit"
                  disabled={isSaving}
                  className="px-6 py-2.5 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-50 text-white rounded-2xl text-xs font-bold transition-all shadow-md shadow-emerald-500/20 flex items-center gap-2"
                >
                  {isSaving && <RefreshCw size={14} className="animate-spin" />}
                  <span>{isEditing ? 'Lưu cập nhật' : 'Tạo mục tiêu'}</span>
                </button>

                <button
                  type="button"
                  onClick={handleCancelForm}
                  disabled={isSaving}
                  className="px-5 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-2xl text-xs font-semibold transition-colors"
                >
                  Hủy bỏ
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Empty State (No Active Goal and not in form mode) */}
        {!isLoading && !activeGoal && !isFormMode && (
          <div className="p-12 text-center bg-white border border-slate-200 rounded-3xl space-y-4 shadow-xl">
            <div className="w-16 h-16 rounded-2xl bg-slate-100/80 text-slate-500 flex items-center justify-center mx-auto border border-slate-200/60">
              <Target size={32} />
            </div>
            <div className="space-y-1">
              <h2 className="text-xl font-bold text-slate-800">Bạn chưa có mục tiêu dinh dưỡng đang hoạt động</h2>
              <p className="text-sm text-slate-500 max-w-md mx-auto leading-relaxed">
                Thiết lập mục tiêu giúp hệ thống cá nhân hóa lượng calo nạp vào và tỷ lệ các chất dinh dưỡng phù hợp với cơ thể bạn.
              </p>
            </div>
            <button
              type="button"
              onClick={handleOpenCreateForm}
              className="inline-flex items-center gap-2 px-5 py-3 bg-emerald-500 hover:bg-emerald-600 text-white rounded-2xl text-xs font-bold transition-colors shadow-md shadow-emerald-500/20"
            >
              <Plus size={16} />
              <span>Thiết lập mục tiêu mới</span>
            </button>
          </div>
        )}

        {/* Active Goal Display Card */}
        {!isLoading && activeGoal && !isFormMode && (
          <div className="space-y-8">
            {/* Main Goal Summary Card */}
            <div className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl space-y-6 shadow-xl">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-200">
                <div className="flex items-center gap-3">
                  <div className={`p-3 rounded-2xl ${activeGoalTypeInfo?.iconBg || 'bg-emerald-500/10 text-emerald-600'}`}>
                    <GoalIcon size={24} />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h2 className="text-lg font-bold text-slate-800">
                        {activeGoalTypeInfo?.label || activeGoal.goal_type}
                      </h2>
                      <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-600 border border-emerald-500/30">
                        Đang hoạt động
                      </span>
                    </div>
                    <p className="text-xs text-slate-500 mt-0.5">
                      {activeGoalTypeInfo?.description || 'Mục tiêu cá nhân hóa của bạn'}
                    </p>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex items-center gap-2 self-start sm:self-auto">
                  <button
                    type="button"
                    onClick={handleOpenEditForm}
                    className="p-2 rounded-xl bg-slate-100/80 hover:bg-slate-100 text-slate-600 hover:text-slate-900 border border-slate-200 transition-colors"
                    title="Chỉnh sửa mục tiêu"
                  >
                    <Edit2 size={16} />
                  </button>

                  <button
                    type="button"
                    onClick={() => setShowDeleteConfirm(true)}
                    className="p-2 rounded-xl bg-rose-500/10 hover:bg-rose-500/20 text-rose-600 border border-rose-500/30 transition-colors"
                    title="Hủy mục tiêu này"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>

              {/* Weight & Timeline Metric Cards */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                {/* Current Weight */}
                <div className="p-4 bg-slate-50 border border-slate-200/90 rounded-2xl">
                  <span className="text-xs text-slate-500 block mb-1">Cân nặng hiện tại</span>
                  <div className="flex items-baseline gap-1">
                    <span className="text-2xl font-bold text-slate-800">
                      {activeGoal.current_weight_kg}
                    </span>
                    <span className="text-xs text-slate-500">kg</span>
                  </div>
                </div>

                {/* Target Weight */}
                <div className="p-4 bg-slate-50 border border-slate-200/90 rounded-2xl">
                  <span className="text-xs text-slate-500 block mb-1">Cân nặng đích</span>
                  <div className="flex items-baseline gap-1">
                    <span className="text-2xl font-bold text-emerald-600">
                      {activeGoal.target_weight_kg != null ? activeGoal.target_weight_kg : '—'}
                    </span>
                    {activeGoal.target_weight_kg != null && (
                      <span className="text-xs text-slate-500">kg</span>
                    )}
                  </div>
                </div>

                {/* Difference */}
                <div className="p-4 bg-slate-50 border border-slate-200/90 rounded-2xl">
                  <span className="text-xs text-slate-500 block mb-1">Mức chênh lệch</span>
                  <div className="flex items-baseline gap-1">
                    <span className="text-2xl font-bold text-slate-800">
                      {activeGoal.target_weight_kg != null && activeGoal.current_weight_kg != null
                        ? Math.abs(Number(activeGoal.target_weight_kg) - Number(activeGoal.current_weight_kg)).toFixed(1)
                        : '—'}
                    </span>
                    {activeGoal.target_weight_kg != null && (
                      <span className="text-xs text-slate-500">kg</span>
                    )}
                  </div>
                </div>

                {/* Target Date */}
                <div className="p-4 bg-slate-50 border border-slate-200/90 rounded-2xl">
                  <span className="text-xs text-slate-500 block mb-1">Ngày hoàn thành</span>
                  <div className="flex items-center gap-1.5 text-slate-800 font-semibold text-sm pt-1">
                    <Calendar size={14} className="text-emerald-600 flex-shrink-0" />
                    <span className="truncate">
                      {activeGoal.target_date || 'Không giới hạn'}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            {/* Calculated Daily Nutrition Targets */}
            <section className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl space-y-6 shadow-xl">
              <div className="flex items-center gap-2.5 pb-4 border-b border-slate-200">
                <div className="p-2 rounded-xl bg-amber-500/10 text-amber-700">
                  <Sparkles size={18} />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-slate-800">
                    Mục tiêu Dinh dưỡng Mỗi ngày
                  </h3>
                  <p className="text-xs text-slate-500">
                    Tính toán tự động theo thể trạng và mức độ vận động của bạn
                  </p>
                </div>
              </div>

              {/* Nutrition Targets Cards */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                {/* Calories */}
                <div className="p-5 bg-slate-50 border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Năng lượng nạp vào</span>
                    <Flame size={16} className="text-amber-700" />
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-amber-700 tracking-tight">
                      {calories.toLocaleString('vi-VN')}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">kcal/ngày</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">Nhu cầu calo mục tiêu</p>
                </div>

                {/* Protein */}
                <div className="p-5 bg-slate-50 border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Chất đạm (Protein)</span>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-600">
                      PRO
                    </span>
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {proteinG}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">g/ngày</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">Hỗ trợ cơ bắp &amp; phục hồi</p>
                </div>

                {/* Carbs */}
                <div className="p-5 bg-slate-50 border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Tinh bột (Carbs)</span>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-blue-500/15 text-blue-600">
                      CHO
                    </span>
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {carbsG}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">g/ngày</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">Cung cấp năng lượng hoạt động</p>
                </div>

                {/* Fat */}
                <div className="p-5 bg-slate-50 border border-slate-200/90 rounded-2xl shadow-sm">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-slate-500">Chất béo (Fat)</span>
                    <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-purple-500/15 text-purple-600">
                      FAT
                    </span>
                  </div>
                  <div className="flex items-baseline gap-1.5">
                    <span className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                      {fatG}
                    </span>
                    <span className="text-xs font-semibold text-slate-500">g/ngày</span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-1">Cân bằng nội tiết &amp; hấp thu</p>
                </div>
              </div>

              {/* Macro Balance Bar */}
              {totalMacroCalories > 0 && (
                <div className="space-y-2 pt-2 border-t border-slate-200/80">
                  <div className="flex items-center justify-between text-xs text-slate-500">
                    <span>Tỷ lệ phân bổ năng lượng (Macro Distribution):</span>
                    <span className="font-semibold text-slate-600">
                      Đạm: {proteinPct}% • Carbs: {carbsPct}% • Béo: {fatPct}%
                    </span>
                  </div>
                  <div className="w-full h-2.5 rounded-full overflow-hidden bg-slate-100 flex">
                    <div
                      className="bg-emerald-500 h-full transition-all duration-300"
                      style={{ width: `${proteinPct}%` }}
                      title={`Đạm: ${proteinPct}%`}
                    />
                    <div
                      className="bg-blue-500 h-full transition-all duration-300"
                      style={{ width: `${carbsPct}%` }}
                      title={`Carbs: ${carbsPct}%`}
                    />
                    <div
                      className="bg-purple-500 h-full transition-all duration-300"
                      style={{ width: `${fatPct}%` }}
                      title={`Chất béo: ${fatPct}%`}
                    />
                  </div>
                </div>
              )}
            </section>
          </div>
        )}

        {/* Delete Confirmation Modal */}
        {showDeleteConfirm && (
          <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-xs flex items-center justify-center p-4 animate-fadeIn">
            <div className="p-6 bg-white border border-slate-200 rounded-3xl max-w-md w-full space-y-4 shadow-2xl">
              <div className="w-12 h-12 rounded-2xl bg-rose-500/10 text-rose-600 flex items-center justify-center">
                <Trash2 size={22} />
              </div>
              <div className="space-y-1">
                <h3 className="text-lg font-bold text-slate-800">Xác nhận hủy mục tiêu?</h3>
                <p className="text-xs text-slate-500 leading-relaxed">
                  Mục tiêu hiện tại sẽ bị hủy kích hoạt. Bạn luôn có thể thiết lập mục tiêu mới bất kỳ lúc nào.
                </p>
              </div>
              <div className="flex items-center justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowDeleteConfirm(false)}
                  disabled={isDeleting}
                  className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl text-xs font-semibold transition-colors"
                >
                  Giữ lại
                </button>
                <button
                  type="button"
                  onClick={handleDeleteGoal}
                  disabled={isDeleting}
                  className="px-4 py-2 bg-rose-500 hover:bg-rose-600 disabled:opacity-50 text-white rounded-xl text-xs font-bold transition-colors flex items-center gap-1.5"
                >
                  {isDeleting && <RefreshCw size={12} className="animate-spin" />}
                  <span>Xác nhận hủy</span>
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </PageTransition>
  );
};

export default GoalsPage;
