import React from 'react';
import { useForm } from 'react-hook-form';
import { Link, useNavigate } from 'react-router-dom';
import { Mail, ArrowLeft, Loader2, RefreshCcw } from 'lucide-react';
import AuthCardLayout from '../layouts/AuthCardLayout';

const ForgotPasswordPage = () => {
  const { register, handleSubmit, formState: { errors } } = useForm();
  const navigate = useNavigate();

  const onSubmit = async (data) => {
    console.log('Forgot password data:', data);
    // Navigate to OTP verification
    navigate('/otp-verification');
  };

  return (
    <AuthCardLayout>
      <div className="space-y-6">
        {/* Icon */}
        <div className="flex justify-center">
          <div className="w-16 h-16 rounded-full bg-[#10b981]/10 flex items-center justify-center">
            <RefreshCcw className="w-8 h-8 text-[#10b981]" />
          </div>
        </div>

        {/* Title */}
        <div className="text-center">
          <h2 className="text-2xl font-bold text-white mb-2">Quên mật khẩu?</h2>
          <p className="text-gray-400 text-sm">
            Đừng lo lắng, chúng tôi sẽ giúp bạn khôi phục mật khẩu một cách an toàn và nhanh chóng.
          </p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
          {/* Email Input */}
          <div className="space-y-2">
            <label className="text-sm font-medium text-gray-300">Địa chỉ Email</label>
            <div className="relative">
              <Mail className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500 h-5 w-5" />
              <input
                type="email"
                placeholder="name@example.com"
                {...register('email', {
                  required: 'Email là bắt buộc',
                  pattern: {
                    value: /^\S+@\S+$/i,
                    message: 'Email không hợp lệ'
                  }
                })}
                className={`w-full pl-10 pr-4 py-3.5 bg-[#0b1116] border ${errors.email ? 'border-red-500' : 'border-gray-700 hover:border-gray-600'} rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-[#10b981]/50 focus:border-[#10b981] transition-all`}
              />
            </div>
            {errors.email && <p className="text-red-400 text-sm">{errors.email.message}</p>}
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            className="w-full bg-[#10b981] hover:bg-[#059669] text-white font-semibold py-3.5 px-4 rounded-xl transition-all duration-200 hover:shadow-[0_0_20px_rgba(16,185,129,0.4)] flex items-center justify-center gap-2"
          >
            Gửi mã xác nhận
            <svg className="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
          </button>
        </form>

        {/* Back to Login */}
        <div className="text-center pt-2">
          <Link
            to="/login"
            className="inline-flex items-center text-gray-400 hover:text-[#10b981] text-sm font-medium transition-colors"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Quay lại trang Đăng nhập
          </Link>
        </div>
      </div>
    </AuthCardLayout>
  );
};

export default ForgotPasswordPage;