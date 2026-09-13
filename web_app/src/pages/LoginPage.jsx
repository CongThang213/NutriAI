import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { Link, useLocation, useNavigate, Navigate } from 'react-router-dom';
import { Eye, EyeOff, Mail, Lock, Loader2, AlertCircle, CheckCircle } from 'lucide-react';
import { useAuth } from '../contexts/useAuth';
import { getApiErrorMessage } from '../api/httpClient';

const LoginPage = () => {
  const { login, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [submitError, setSubmitError] = useState('');

  const successMessage = location.state?.message || '';
  const prefillEmail = location.state?.email || '';
  const redirectPath = location.state?.from || '/dashboard';

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm({
    defaultValues: {
      email: prefillEmail,
      password: '',
    },
  });

  useEffect(() => {
    if (prefillEmail) {
      setValue('email', prefillEmail);
    }
  }, [prefillEmail, setValue]);

  // If already authenticated, redirect to /dashboard
  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  const onSubmit = async (data) => {
    if (isLoading) return;

    setIsLoading(true);
    setSubmitError('');

    try {
      await login({
        email: data.email.trim(),
        password: data.password,
      });
      navigate(redirectPath, { replace: true });
    } catch (error) {
      setSubmitError(getApiErrorMessage(error, 'Đăng nhập không thành công. Vui lòng thử lại.'));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0b1116] flex flex-col justify-center items-center px-4 py-12 text-white">
      {/* Brand Header */}
      <div className="flex items-center gap-3 mb-8">
        <div className="w-10 h-10 bg-[#10b981] rounded-xl flex items-center justify-center text-white font-bold text-xl shadow-[0_0_20px_rgba(16,185,129,0.5)]">
          N
        </div>
        <span className="text-2xl font-bold tracking-tight text-white">NutriSmartAI</span>
      </div>

      {/* Centered Auth Card */}
      <div className="w-full max-w-md bg-[#141c24] rounded-2xl p-8 border border-gray-800 shadow-2xl">
        <div className="text-center mb-6">
          <h1 className="text-2xl font-bold text-white mb-2">Đăng nhập tài khoản</h1>
          <p className="text-gray-400 text-sm">Chào mừng bạn quay lại hệ thống dinh dưỡng thông minh</p>
        </div>

        {/* Success banner from registration */}
        {successMessage && (
          <div className="mb-5 rounded-xl border border-emerald-500/40 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-300 flex items-start gap-2.5">
            <CheckCircle className="w-5 h-5 text-emerald-400 flex-shrink-0 mt-0.5" />
            <span>{successMessage}</span>
          </div>
        )}

        {/* Error banner */}
        {submitError && (
          <div className="mb-5 rounded-xl border border-red-500/40 bg-red-500/10 px-4 py-3 text-sm text-red-300 flex items-start gap-2.5" role="alert">
            <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
            <span>{submitError}</span>
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
          {/* Email field */}
          <div className="space-y-2">
            <label htmlFor="login-email" className="block text-sm font-medium text-gray-300">
              Địa chỉ Email
            </label>
            <div className="relative">
              <Mail className="absolute left-3.5 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5 pointer-events-none" />
              <input
                id="login-email"
                type="email"
                autoComplete="email"
                placeholder="name@example.com"
                aria-invalid={Boolean(errors.email)}
                aria-describedby={errors.email ? 'login-email-error' : undefined}
                {...register('email', {
                  required: 'Vui lòng nhập địa chỉ email',
                  pattern: {
                    value: /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/,
                    message: 'Địa chỉ email không đúng định dạng',
                  },
                })}
                className={`w-full pl-11 pr-4 py-3 bg-[#0b1116] border ${
                  errors.email ? 'border-red-500 focus:ring-red-500/30' : 'border-gray-700 hover:border-gray-600 focus:border-[#10b981] focus:ring-[#10b981]/30'
                } rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 transition-all text-sm`}
              />
            </div>
            {errors.email && (
              <p id="login-email-error" className="text-red-400 text-xs mt-1">
                {errors.email.message}
              </p>
            )}
          </div>

          {/* Password field */}
          <div className="space-y-2">
            <div className="flex justify-between items-center">
              <label htmlFor="login-password" className="block text-sm font-medium text-gray-300">
                Mật khẩu
              </label>
              <Link
                to="/forgot-password"
                className="text-xs text-[#10b981] hover:text-[#059669] transition-colors"
                tabIndex={0}
              >
                Quên mật khẩu?
              </Link>
            </div>
            <div className="relative">
              <Lock className="absolute left-3.5 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5 pointer-events-none" />
              <input
                id="login-password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="current-password"
                placeholder="Nhập mật khẩu của bạn"
                aria-invalid={Boolean(errors.password)}
                aria-describedby={errors.password ? 'login-password-error' : undefined}
                {...register('password', {
                  required: 'Vui lòng nhập mật khẩu',
                })}
                className={`w-full pl-11 pr-11 py-3 bg-[#0b1116] border ${
                  errors.password ? 'border-red-500 focus:ring-red-500/30' : 'border-gray-700 hover:border-gray-600 focus:border-[#10b981] focus:ring-[#10b981]/30'
                } rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 transition-all text-sm`}
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={showPassword ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
                className="absolute right-3.5 top-1/2 transform -translate-y-1/2 text-gray-500 hover:text-gray-300 transition-colors p-1"
              >
                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            {errors.password && (
              <p id="login-password-error" className="text-red-400 text-xs mt-1">
                {errors.password.message}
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
                <span>Đang đăng nhập...</span>
              </>
            ) : (
              <span>Đăng nhập</span>
            )}
          </button>
        </form>

        {/* Link to Register */}
        <div className="text-center pt-6 mt-6 border-t border-gray-800 text-sm text-gray-400">
          Chưa có tài khoản?{' '}
          <Link
            to="/register"
            className="text-[#10b981] hover:text-[#059669] font-medium transition-colors ml-1"
          >
            Đăng ký ngay
          </Link>
        </div>
      </div>

      {/* Footer copyright */}
      <p className="text-xs text-gray-600 mt-8 text-center">
        © 2026 NutriAI. Nền tảng dinh dưỡng thông minh.
      </p>
    </div>
  );
};

export default LoginPage;