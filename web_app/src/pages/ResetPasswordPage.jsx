import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { useNavigate, Link } from 'react-router-dom';
import { Lock, RefreshCw, Eye, EyeOff, Shield, Check, X, Loader2, XCircle } from 'lucide-react';
import AuthCardLayout from '../layouts/AuthCardLayout';

const ResetPasswordPage = () => {
  const { register, handleSubmit, watch, formState: { errors } } = useForm();
  const navigate = useNavigate();
  const password = watch('password', '');
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [showToast, setShowToast] = useState(false);

  const [passwordStrength, setPasswordStrength] = useState({
    score: 0,
    requirements: {
      length: false,
      uppercase: false,
      lowercase: false,
      number: false,
      special: false,
    }
  });

  useEffect(() => {
    const requirements = {
      length: password.length >= 8,
      uppercase: /[A-Z]/.test(password),
      lowercase: /[a-z]/.test(password),
      number: /\d/.test(password),
      special: /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password),
    };
    const score = Object.values(requirements).filter(Boolean).length;
    setPasswordStrength({ score, requirements });
  }, [password]);

  const onSubmit = async (data) => {
    setIsLoading(true);
    await new Promise(resolve => setTimeout(resolve, 1500));
    console.log('Reset password data:', data);
    setIsLoading(false);
    setShowToast(true);
    setTimeout(() => {
      navigate('/success');
    }, 2000);
  };

  const getStrengthColor = () => {
    if (passwordStrength.score <= 2) return 'bg-red-500';
    if (passwordStrength.score <= 3) return 'bg-yellow-500';
    if (passwordStrength.score <= 4) return 'bg-blue-500';
    return 'bg-[#10b981]';
  };

  const getStrengthText = () => {
    if (passwordStrength.score <= 2) return 'Yếu';
    if (passwordStrength.score <= 3) return 'Trung bình';
    if (passwordStrength.score <= 4) return 'Khá';
    return 'An toàn cao';
  };

  const RequirementItem = ({ met, text }) => (
    <div className={`flex items-center text-xs ${met ? 'text-[#10b981]' : 'text-gray-500'}`}>
      {met ? <Check className="w-3.5 h-3.5 mr-1.5" /> : <X className="w-3.5 h-3.5 mr-1.5" />}
      {text}
    </div>
  );

  return (
    <AuthCardLayout>
      <div className="space-y-6">
        {/* 2 Column Layout */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          
          {/* Left Column - Title & Info */}
          <div className="space-y-6">
            <div>
              <h2 className="text-2xl font-bold text-white mb-2">Đặt lại mật khẩu</h2>
              <p className="text-gray-400 text-sm">
                Bảo mật tài khoản của bạn với mật khẩu mới.
              </p>
            </div>

            {/* Security Info Card */}
            <div className="bg-[#0b1116] rounded-xl p-4 border border-gray-800">
              <div className="flex items-center gap-3 mb-2">
                <div className="w-10 h-10 rounded-full bg-[#10b981]/10 flex items-center justify-center">
                  <Shield className="w-5 h-5 text-[#10b981]" />
                </div>
                <div>
                  <h4 className="text-white font-semibold text-sm">Mã hóa chuẩn AES-256</h4>
                  <p className="text-gray-500 text-xs">Dữ liệu được bảo vệ an toàn</p>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column - Form */}
          <div>
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              {/* New Password */}
              <div className="space-y-2">
                <label className="text-sm font-medium text-gray-300">Mật khẩu mới</label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5" />
                  <input
                    type={showPassword ? 'text' : 'password'}
                    placeholder="Nhập mật khẩu mới"
                    {...register('password', { 
                      required: 'Mật khẩu là bắt buộc',
                      minLength: { value: 8, message: 'Mật khẩu phải có ít nhất 8 ký tự' }
                    })}
                    className={`w-full pl-10 pr-12 py-3 bg-[#0b1116] border ${errors.password ? 'border-red-500' : 'border-gray-700 hover:border-gray-600'} rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-[#10b981]/50 focus:border-[#10b981] transition-all`}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-500 hover:text-white transition-colors"
                  >
                    {showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                  </button>
                </div>
                {errors.password && <p className="text-red-400 text-sm">{errors.password.message}</p>}
              </div>

              {/* Confirm Password */}
              <div className="space-y-2">
                <label className="text-sm font-medium text-gray-300">Xác nhận mật khẩu</label>
                <div className="relative">
                  <RefreshCw className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5" />
                  <input
                    type={showConfirmPassword ? 'text' : 'password'}
                    placeholder="Nhập lại mật khẩu"
                    {...register('confirmPassword', {
                      required: 'Xác nhận mật khẩu là bắt buộc',
                      validate: value => value === password || 'Mật khẩu không khớp'
                    })}
                    className={`w-full pl-10 pr-12 py-3 bg-[#0b1116] border ${errors.confirmPassword ? 'border-red-500' : 'border-gray-700 hover:border-gray-600'} rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-[#10b981]/50 focus:border-[#10b981] transition-all`}
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                    className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-500 hover:text-white transition-colors"
                  >
                    {showConfirmPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
                  </button>
                </div>
                {errors.confirmPassword && <p className="text-red-400 text-sm">{errors.confirmPassword.message}</p>}
              </div>

              {/* Password Strength Bar */}
              {password.length > 0 && (
                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-xs text-gray-400">CHỈ SỐ BẢO MẬT</span>
                    <span className={`text-xs font-semibold ${
                      passwordStrength.score <= 2 ? 'text-red-400' : 
                      passwordStrength.score <= 3 ? 'text-yellow-400' : 
                      passwordStrength.score <= 4 ? 'text-blue-400' : 'text-[#10b981]'
                    }`}>
                      {getStrengthText()}
                    </span>
                  </div>
                  <div className="h-1.5 bg-gray-700 rounded-full overflow-hidden">
                    <div 
                      className={`h-full rounded-full transition-all duration-300 ${getStrengthColor()}`}
                      style={{ width: `${(passwordStrength.score / 5) * 100}%` }}
                    />
                  </div>
                </div>
              )}

              {/* Requirements Checklist */}
              <div className="grid grid-cols-2 gap-2 p-3 bg-[#0b1116] rounded-xl border border-gray-800">
                <RequirementItem met={passwordStrength.requirements.length} text="Ít nhất 8 ký tự" />
                <RequirementItem met={passwordStrength.requirements.special} text="Ký tự đặc biệt" />
                <RequirementItem met={passwordStrength.requirements.uppercase} text="Chữ in hoa" />
                <RequirementItem met={passwordStrength.requirements.lowercase} text="Chữ thường" />
              </div>

              {/* Submit Button */}
              <button
                type="submit"
                disabled={isLoading}
                className="w-full bg-[#10b981] hover:bg-[#059669] text-white font-semibold py-3.5 px-4 rounded-xl transition-all duration-200 hover:shadow-[0_0_20px_rgba(16,185,129,0.4)] disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" />
                    Đang cập nhật...
                  </>
                ) : (
                  <>
                    Cập nhật mật khẩu mới
                  </>
                )}
              </button>

              {/* Disclaimer */}
              <p className="text-xs text-gray-500 text-center uppercase">
                Vui lòng không sử dụng mật khẩu đã sử dụng trước đó
              </p>
            </form>
          </div>
        </div>
      </div>

      {/* Toast Notification */}
      {showToast && (
        <div className="fixed bottom-6 right-6 z-50 animate-slide-up">
          <div className="bg-[#10b981] text-white px-6 py-4 rounded-xl shadow-lg flex items-center gap-3 min-w-[300px]">
            <div className="w-8 h-8 rounded-full bg-white/20 flex items-center justify-center flex-shrink-0">
              <Check className="w-5 h-5" />
            </div>
            <div className="flex-1">
              <h4 className="font-semibold">Cập nhật thành công</h4>
              <p className="text-sm text-white/80">Mật khẩu đã được thay đổi</p>
            </div>
            <button 
              onClick={() => setShowToast(false)}
              className="text-white/80 hover:text-white"
            >
              <XCircle className="w-5 h-5" />
            </button>
          </div>
        </div>
      )}
    </AuthCardLayout>
  );
};

export default ResetPasswordPage;