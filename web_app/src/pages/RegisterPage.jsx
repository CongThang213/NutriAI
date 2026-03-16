import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { Link, useNavigate } from 'react-router-dom';
import { User, Mail, Lock, Calendar, Target, Eye, EyeOff, Loader2, Check } from 'lucide-react';
import AuthSplitLayout from '../layouts/AuthSplitLayout';
import { useAuth } from '../contexts/useAuth';
import { getApiErrorMessage } from '../api/httpClient';

const RegisterPage = () => {
  const { register, handleSubmit, watch, formState: { errors } } = useForm();
  const navigate = useNavigate();
  const password = watch('password', '');
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [submitError, setSubmitError] = useState('');
  const { register: registerUser } = useAuth();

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
      special: /[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?]/.test(password),
    };
    const score = Object.values(requirements).filter(Boolean).length;
    setPasswordStrength({ score, requirements });
  }, [password]);

  const onSubmit = async (data) => {
    setIsLoading(true);
    setSubmitError('');

    try {
      await registerUser({
        email: data.email,
        password: data.password,
        fullName: data.fullName,
      });
      navigate('/success');
    } catch (error) {
      setSubmitError(getApiErrorMessage(error, 'Dang ky that bai. Vui long thu lai.'));
    } finally {
      setIsLoading(false);
    }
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
    return 'Tốt';
  };

  const currentYear = new Date().getFullYear();
  const years = Array.from({ length: 100 }, (_, i) => currentYear - i);

  const benefits = [
    'Cá nhân hóa kế hoạch dinh dưỡng',
    'Theo dõi cân nặng và sức khỏe',
    'Nhận hỗ trợ từ chuyên gia AI'
  ];

  return (
    <AuthSplitLayout>
      <div className="flex flex-col lg:flex-row gap-8">
        {/* Left Side - Benefits */}
        <div className="hidden lg:flex lg:w-[40%] flex-col justify-center">
          <h2 className="text-3xl font-bold text-white mb-6 leading-tight">
            Bắt đầu hành trình<br />
            <span className="text-[#10b981]">sống khỏe mạnh</span>
          </h2>
          
          <div className="space-y-4">
            {benefits.map((benefit, index) => (
              <div key={index} className="flex items-center gap-3">
                <div className="w-6 h-6 rounded-full bg-[#10b981]/20 flex items-center justify-center flex-shrink-0">
                  <Check className="w-3.5 h-3.5 text-[#10b981]" />
                </div>
                <span className="text-gray-300">{benefit}</span>
              </div>
            ))}
          </div>

          <div className="mt-8 pt-8 border-t border-gray-700">
            <p className="text-gray-400 text-sm">
              Đã có tài khoản?{' '}
              <Link to="/login" className="text-[#10b981] hover:text-[#059669] font-semibold transition-colors">
                Đăng nhập ngay
              </Link>
            </p>
          </div>
        </div>

        {/* Right Side - Form */}
        <div className="lg:w-[60%] space-y-6">
          <div className="lg:hidden text-center mb-4">
            <h2 className="text-2xl font-bold text-white">Bắt đầu hành trình sống khỏe</h2>
          </div>

          <div className="bg-[#141c24] rounded-2xl p-6 border border-gray-800">
            <h3 className="text-xl font-bold text-white mb-6">Đăng ký tài khoản</h3>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
              {submitError && (
                <div className="rounded-xl border border-red-500/40 bg-red-500/10 px-4 py-3 text-sm text-red-300">
                  {submitError}
                </div>
              )}

              {/* Account Info Section */}
              <div className="space-y-1">
                <label className="text-sm font-semibold text-gray-300 uppercase tracking-wide">THÔNG TIN TÀI KHOẢN</label>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Full Name */}
                <div className="relative">
                  <User className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5" />
                  <input
                    type="text"
                    placeholder="Họ và tên"
                    {...register('fullName', { required: 'Họ tên là bắt buộc' })}
                    className={`w-full pl-10 pr-4 py-3 bg-[#0b1116] border ${errors.fullName ? 'border-red-500' : 'border-gray-700 hover:border-gray-600'} rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-[#10b981]/50 focus:border-[#10b981] transition-all`}
                  />
                  {errors.fullName && <p className="text-red-400 text-sm mt-1">{errors.fullName.message}</p>}
                </div>

                {/* Email */}
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5" />
                  <input
                    type="email"
                    placeholder="Email"
                    {...register('email', {
                      required: 'Email là bắt buộc',
                      pattern: {
                        value: /^\S+@\S+$/i,
                        message: 'Email không hợp lệ'
                      }
                    })}
                    className={`w-full pl-10 pr-4 py-3 bg-[#0b1116] border ${errors.email ? 'border-red-500' : 'border-gray-700 hover:border-gray-600'} rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-[#10b981]/50 focus:border-[#10b981] transition-all`}
                  />
                  {errors.email && <p className="text-red-400 text-sm mt-1">{errors.email.message}</p>}
                </div>

                {/* Password */}
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5" />
                  <input
                    type={showPassword ? 'text' : 'password'}
                    placeholder="Mật khẩu"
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
                  {errors.password && <p className="text-red-400 text-sm mt-1">{errors.password.message}</p>}
                </div>

                {/* Confirm Password */}
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5" />
                  <input
                    type={showConfirmPassword ? 'text' : 'password'}
                    placeholder="Xác nhận mật khẩu"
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
                  {errors.confirmPassword && <p className="text-red-400 text-sm mt-1">{errors.confirmPassword.message}</p>}
                </div>
              </div>

              {/* Password Strength Bar */}
              {password.length > 0 && (
                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-gray-400">Độ mạnh mật khẩu</span>
                    <span className={`text-sm font-medium ${
                      passwordStrength.score <= 2 ? 'text-red-400' : 
                      passwordStrength.score <= 3 ? 'text-yellow-400' : 
                      passwordStrength.score <= 4 ? 'text-blue-400' : 'text-[#10b981]'
                    }`}>
                      {getStrengthText()}
                    </span>
                  </div>
                  <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
                    <div 
                      className={`h-full rounded-full transition-all duration-300 ${getStrengthColor()}`}
                      style={{ width: `${(passwordStrength.score / 5) * 100}%` }}
                    />
                  </div>
                </div>
              )}

              {/* Basic Info Section */}
              <div className="space-y-1 pt-4">
                <label className="text-sm font-semibold text-gray-300 uppercase tracking-wide">CHỈ SỐ CƠ BẢN</label>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {/* Gender */}
                <div className="relative">
                  <select
                    {...register('gender', { required: 'Vui lòng chọn giới tính' })}
                    className={`w-full pl-4 pr-10 py-3 bg-[#0b1116] border ${errors.gender ? 'border-red-500' : 'border-gray-700 hover:border-gray-600'} rounded-xl text-white appearance-none focus:outline-none focus:ring-2 focus:ring-[#10b981]/50 focus:border-[#10b981] transition-all`}
                  >
                    <option value="">Giới tính</option>
                    <option value="male">Nam</option>
                    <option value="female">Nữ</option>
                    <option value="other">Khác</option>
                  </select>
                  <div className="absolute right-3 top-1/2 transform -translate-y-1/2 pointer-events-none">
                    <svg className="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                    </svg>
                  </div>
                  {errors.gender && <p className="text-red-400 text-sm mt-1">{errors.gender.message}</p>}
                </div>

                {/* Year of Birth */}
                <div className="relative">
                  <Calendar className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5 pointer-events-none z-10" />
                  <select
                    {...register('birthYear', { required: 'Vui lòng chọn năm sinh' })}
                    className={`w-full pl-10 pr-10 py-3 bg-[#0b1116] border ${errors.birthYear ? 'border-red-500' : 'border-gray-700 hover:border-gray-600'} rounded-xl text-white appearance-none focus:outline-none focus:ring-2 focus:ring-[#10b981]/50 focus:border-[#10b981] transition-all`}
                  >
                    <option value="">Năm sinh</option>
                    {years.map(year => (
                      <option key={year} value={year}>{year}</option>
                    ))}
                  </select>
                  <div className="absolute right-3 top-1/2 transform -translate-y-1/2 pointer-events-none">
                    <svg className="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                    </svg>
                  </div>
                  {errors.birthYear && <p className="text-red-400 text-sm mt-1">{errors.birthYear.message}</p>}
                </div>

                {/* Health Goal */}
                <div className="relative">
                  <Target className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5 pointer-events-none z-10" />
                  <select
                    {...register('healthGoal', { required: 'Vui lòng chọn mục tiêu' })}
                    className={`w-full pl-10 pr-10 py-3 bg-[#0b1116] border ${errors.healthGoal ? 'border-red-500' : 'border-gray-700 hover:border-gray-600'} rounded-xl text-white appearance-none focus:outline-none focus:ring-2 focus:ring-[#10b981]/50 focus:border-[#10b981] transition-all`}
                  >
                    <option value="">Mục tiêu sức khỏe</option>
                    <option value="lose_weight">Giảm cân</option>
                    <option value="gain_weight">Tăng cân</option>
                    <option value="maintain">Giữ cân</option>
                    <option value="muscle">Tăng cơ</option>
                    <option value="healthy">Ăn uống lành mạnh</option>
                  </select>
                  <div className="absolute right-3 top-1/2 transform -translate-y-1/2 pointer-events-none">
                    <svg className="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                    </svg>
                  </div>
                  {errors.healthGoal && <p className="text-red-400 text-sm mt-1">{errors.healthGoal.message}</p>}
                </div>
              </div>

              {/* Terms */}
              <div className="flex items-start gap-3 pt-2">
                <input 
                  type="checkbox"
                  {...register('terms', { required: 'Bạn phải đồng ý với điều khoản' })}
                  className="w-4 h-4 mt-0.5 rounded border-gray-600 bg-[#0b1116] text-[#10b981] focus:ring-[#10b981]/50 focus:ring-offset-0"
                />
                <span className="text-sm text-gray-400">
                  Tôi đồng ý với{' '}
                  <Link to="/terms" className="text-[#10b981] hover:text-[#059669]">Điều khoản sử dụng</Link>
                  {' '}và{' '}
                  <Link to="/privacy" className="text-[#10b981] hover:text-[#059669]">Chính sách bảo mật</Link>
                </span>
              </div>
              {errors.terms && <p className="text-red-400 text-sm">{errors.terms.message}</p>}

              {/* Register Button */}
              <button
                type="submit"
                disabled={isLoading}
                className="w-full bg-[#10b981] hover:bg-[#059669] text-white font-semibold py-3.5 px-4 rounded-xl transition-all duration-200 hover:shadow-[0_0_20px_rgba(16,185,129,0.4)] disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" />
                    Đang đăng ký...
                  </>
                ) : (
                  <>
                    Đăng ký ngay
                    <svg className="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
                    </svg>
                  </>
                )}
              </button>
            </form>
          </div>

          {/* Mobile only - Login link */}
          <div className="lg:hidden text-center">
            <p className="text-gray-400">
              Đã có tài khoản?{' '}
              <Link to="/login" className="text-[#10b981] hover:text-[#059669] font-semibold">
                Đăng nhập ngay
              </Link>
            </p>
          </div>

          {/* Copyright */}
          <div className="text-center pt-2">
            <p className="text-xs text-gray-500">
              © 2024 NutriSmartAI. All rights reserved.
            </p>
          </div>
        </div>
      </div>
    </AuthSplitLayout>
  );
};

export default RegisterPage;