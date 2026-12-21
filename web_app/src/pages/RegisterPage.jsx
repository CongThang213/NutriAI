import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { Link, useNavigate, Navigate } from 'react-router-dom';
import { User, Mail, Lock, Eye, EyeOff, Loader2, AlertCircle, Check, X } from 'lucide-react';
import { useAuth } from '../contexts/useAuth';
import { getApiErrorMessage } from '../api/httpClient';

const RegisterPage = () => {
  const { register: registerUser, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [submitError, setSubmitError] = useState('');

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm({
    defaultValues: {
      fullName: '',
      email: '',
      password: '',
      confirmPassword: '',
    },
    mode: 'onTouched',
  });

  const passwordValue = watch('password', '');

  // Backend validation requirements from app/schemas/user.py:
  // 1. Min 8 characters
  // 2. At least one uppercase letter (A-Z)
  // 3. At least one digit (0-9)
  const passwordCriteria = {
    length: passwordValue.length >= 8,
    uppercase: /[A-Z]/.test(passwordValue),
    digit: /\d/.test(passwordValue),
  };

  // If already authenticated, redirect to /dashboard
  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  const onSubmit = async (data) => {
    if (isLoading) return;

    setIsLoading(true);
    setSubmitError('');

    try {
      await registerUser({
        email: data.email.trim(),
        password: data.password,
        fullName: data.fullName.trim(),
      });

      // Backend requires login after registration (no tokens returned on /auth/register)
      navigate('/login', {
        replace: true,
        state: {
          message: 'Đăng ký tài khoản thành công! Vui lòng đăng nhập.',
          email: data.email.trim(),
        },
      });
    } catch (error) {
      setSubmitError(getApiErrorMessage(error, 'Đăng ký không thành công. Vui lòng thử lại.'));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-cream flex flex-col justify-center items-center px-4 py-12 text-slate-800">
      {/* Brand Header */}
      <div className="flex items-center gap-3 mb-8">
        <div className="w-10 h-10 bg-[#10b981] rounded-xl flex items-center justify-center text-white font-bold text-xl shadow-[0_0_20px_rgba(16,185,129,0.5)]">
          N
        </div>
        <span className="text-2xl font-bold tracking-tight text-slate-800">NutriSmartAI</span>
      </div>

      {/* Centered Auth Card */}
      <div className="w-full max-w-md bg-white rounded-2xl p-8 border border-slate-200 shadow-2xl">
        <div className="text-center mb-6">
          <h1 className="text-2xl font-bold text-slate-800 mb-2">Tạo tài khoản mới</h1>
          <p className="text-slate-500 text-sm">Bắt đầu hành trình chăm sóc sức khỏe và dinh dưỡng</p>
        </div>

        {/* Error banner */}
        {submitError && (
          <div className="mb-5 rounded-xl border border-red-500/40 bg-red-500/10 px-4 py-3 text-sm text-red-600 flex items-start gap-2.5" role="alert">
            <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
            <span>{submitError}</span>
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          {/* Full Name */}
          <div className="space-y-1.5">
            <label htmlFor="register-fullName" className="block text-sm font-medium text-slate-600">
              Họ và tên
            </label>
            <div className="relative">
              <User className="absolute left-3.5 top-1/2 transform -translate-y-1/2 text-slate-500 h-5 w-5 pointer-events-none" />
              <input
                id="register-fullName"
                type="text"
                autoComplete="name"
                placeholder="Nguyễn Văn A"
                aria-invalid={Boolean(errors.fullName)}
                aria-describedby={errors.fullName ? 'register-fullName-error' : undefined}
                {...register('fullName', {
                  required: 'Vui lòng nhập họ và tên',
                  minLength: {
                    value: 2,
                    message: 'Họ tên phải có ít nhất 2 ký tự',
                  },
                  maxLength: {
                    value: 255,
                    message: 'Họ tên không được vượt quá 255 ký tự',
                  },
                })}
                className={`w-full pl-11 pr-4 py-3 bg-cream border ${
                  errors.fullName ? 'border-red-500 focus:ring-red-500/30' : 'border-slate-200 hover:border-slate-300 focus:border-[#10b981] focus:ring-[#10b981]/30'
                } rounded-xl text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 transition-all text-sm`}
              />
            </div>
            {errors.fullName && (
              <p id="register-fullName-error" className="text-red-600 text-xs mt-1">
                {errors.fullName.message}
              </p>
            )}
          </div>

          {/* Email */}
          <div className="space-y-1.5">
            <label htmlFor="register-email" className="block text-sm font-medium text-slate-600">
              Địa chỉ Email
            </label>
            <div className="relative">
              <Mail className="absolute left-3.5 top-1/2 transform -translate-y-1/2 text-slate-500 h-5 w-5 pointer-events-none" />
              <input
                id="register-email"
                type="email"
                autoComplete="email"
                placeholder="name@example.com"
                aria-invalid={Boolean(errors.email)}
                aria-describedby={errors.email ? 'register-email-error' : undefined}
                {...register('email', {
                  required: 'Vui lòng nhập địa chỉ email',
                  pattern: {
                    value: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/,
                    message: 'Địa chỉ email không đúng định dạng',
                  },
                })}
                className={`w-full pl-11 pr-4 py-3 bg-cream border ${
                  errors.email ? 'border-red-500 focus:ring-red-500/30' : 'border-slate-200 hover:border-slate-300 focus:border-[#10b981] focus:ring-[#10b981]/30'
                } rounded-xl text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 transition-all text-sm`}
              />
            </div>
            {errors.email && (
              <p id="register-email-error" className="text-red-600 text-xs mt-1">
                {errors.email.message}
              </p>
            )}
          </div>

          {/* Password */}
          <div className="space-y-1.5">
            <label htmlFor="register-password" className="block text-sm font-medium text-slate-600">
              Mật khẩu
            </label>
            <div className="relative">
              <Lock className="absolute left-3.5 top-1/2 transform -translate-y-1/2 text-slate-500 h-5 w-5 pointer-events-none" />
              <input
                id="register-password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="new-password"
                placeholder="Tối thiểu 8 ký tự, có chữ hoa và số"
                aria-invalid={Boolean(errors.password)}
                aria-describedby={errors.password ? 'register-password-error' : undefined}
                {...register('password', {
                  required: 'Vui lòng nhập mật khẩu',
                  minLength: {
                    value: 8,
                    message: 'Mật khẩu phải có ít nhất 8 ký tự',
                  },
                  validate: {
                    hasUppercase: (v) => /[A-Z]/.test(v) || 'Mật khẩu phải chứa ít nhất 1 chữ hoa',
                    hasDigit: (v) => /\d/.test(v) || 'Mật khẩu phải chứa ít nhất 1 chữ số',
                  },
                })}
                className={`w-full pl-11 pr-11 py-3 bg-cream border ${
                  errors.password ? 'border-red-500 focus:ring-red-500/30' : 'border-slate-200 hover:border-slate-300 focus:border-[#10b981] focus:ring-[#10b981]/30'
                } rounded-xl text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 transition-all text-sm`}
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={showPassword ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
                className="absolute right-3.5 top-1/2 transform -translate-y-1/2 text-slate-500 hover:text-slate-600 transition-colors p-1"
              >
                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            {errors.password && (
              <p id="register-password-error" className="text-red-600 text-xs mt-1">
                {errors.password.message}
              </p>
            )}

            {/* Password Criteria Checklist */}
            {passwordValue.length > 0 && (
              <div className="bg-cream rounded-xl p-3 border border-slate-200 space-y-1 mt-2 text-xs">
                <p className="text-slate-500 font-medium mb-1.5">Yêu cầu mật khẩu của hệ thống:</p>
                <div className={`flex items-center gap-2 ${passwordCriteria.length ? 'text-emerald-600' : 'text-slate-500'}`}>
                  {passwordCriteria.length ? <Check size={14} className="flex-shrink-0" /> : <X size={14} className="flex-shrink-0" />}
                  <span>Ít nhất 8 ký tự</span>
                </div>
                <div className={`flex items-center gap-2 ${passwordCriteria.uppercase ? 'text-emerald-600' : 'text-slate-500'}`}>
                  {passwordCriteria.uppercase ? <Check size={14} className="flex-shrink-0" /> : <X size={14} className="flex-shrink-0" />}
                  <span>Chứa ít nhất 1 chữ hoa (A-Z)</span>
                </div>
                <div className={`flex items-center gap-2 ${passwordCriteria.digit ? 'text-emerald-600' : 'text-slate-500'}`}>
                  {passwordCriteria.digit ? <Check size={14} className="flex-shrink-0" /> : <X size={14} className="flex-shrink-0" />}
                  <span>Chứa ít nhất 1 chữ số (0-9)</span>
                </div>
              </div>
            )}
          </div>

          {/* Confirm Password */}
          <div className="space-y-1.5">
            <label htmlFor="register-confirmPassword" className="block text-sm font-medium text-slate-600">
              Xác nhận mật khẩu
            </label>
            <div className="relative">
              <Lock className="absolute left-3.5 top-1/2 transform -translate-y-1/2 text-slate-500 h-5 w-5 pointer-events-none" />
              <input
                id="register-confirmPassword"
                type={showConfirmPassword ? 'text' : 'password'}
                autoComplete="new-password"
                placeholder="Nhập lại mật khẩu"
                aria-invalid={Boolean(errors.confirmPassword)}
                aria-describedby={errors.confirmPassword ? 'register-confirmPassword-error' : undefined}
                {...register('confirmPassword', {
                  required: 'Vui lòng xác nhận lại mật khẩu',
                  validate: (v) => v === passwordValue || 'Mật khẩu xác nhận không khớp',
                })}
                className={`w-full pl-11 pr-11 py-3 bg-cream border ${
                  errors.confirmPassword ? 'border-red-500 focus:ring-red-500/30' : 'border-slate-200 hover:border-slate-300 focus:border-[#10b981] focus:ring-[#10b981]/30'
                } rounded-xl text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 transition-all text-sm`}
              />
              <button
                type="button"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                aria-label={showConfirmPassword ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
                className="absolute right-3.5 top-1/2 transform -translate-y-1/2 text-slate-500 hover:text-slate-600 transition-colors p-1"
              >
                {showConfirmPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            {errors.confirmPassword && (
              <p id="register-confirmPassword-error" className="text-red-600 text-xs mt-1">
                {errors.confirmPassword.message}
              </p>
            )}
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full mt-2 bg-[#10b981] hover:bg-[#059669] text-white font-semibold py-3 px-4 rounded-xl transition-all duration-200 shadow-lg shadow-[#10b981]/20 hover:shadow-[#10b981]/40 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 text-sm"
          >
            {isLoading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Đang tạo tài khoản...</span>
              </>
            ) : (
              <span>Đăng ký tài khoản</span>
            )}
          </button>
        </form>

        {/* Link to Login */}
        <div className="text-center pt-6 mt-6 border-t border-slate-200 text-sm text-slate-500">
          Đã có tài khoản?{' '}
          <Link
            to="/login"
            className="text-[#10b981] hover:text-[#059669] font-medium transition-colors ml-1"
          >
            Đăng nhập ngay
          </Link>
        </div>
      </div>

      {/* Footer copyright */}
      <p className="text-xs text-slate-400 mt-8 text-center">
        © 2026 NutriAI. Nền tảng dinh dưỡng thông minh.
      </p>
    </div>
  );
};

export default RegisterPage;