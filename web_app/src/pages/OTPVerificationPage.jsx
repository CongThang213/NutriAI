import React, { useState, useEffect, useRef } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { ArrowLeft, Mail, Loader2 } from 'lucide-react';
import AuthCardLayout from '../layouts/AuthCardLayout';

const OTPVerificationPage = () => {
  const [otp, setOtp] = useState(['', '', '', '', '', '']);
  const [timeLeft, setTimeLeft] = useState(120); // 2 minutes
  const [isLoading, setIsLoading] = useState(false);
  const [focusedIndex, setFocusedIndex] = useState(0);
  const inputRefs = useRef([]);
  const navigate = useNavigate();

  useEffect(() => {
    if (timeLeft > 0) {
      const timer = setTimeout(() => setTimeLeft(timeLeft - 1), 1000);
      return () => clearTimeout(timer);
    }
  }, [timeLeft]);

  const handleChange = (index, value) => {
    if (value.length > 1) return;

    const newOtp = [...otp];
    newOtp[index] = value;
    setOtp(newOtp);

    if (value && index < 5) {
      inputRefs.current[index + 1].focus();
    }
  };

  const handleKeyDown = (index, e) => {
    if (e.key === 'Backspace' && !otp[index] && index > 0) {
      inputRefs.current[index - 1].focus();
    }
  };

  const handlePaste = (e) => {
    e.preventDefault();
    const pasteData = e.clipboardData.getData('text').slice(0, 6);
    if (!/^\d+$/.test(pasteData)) return;
    
    const newOtp = pasteData.split('').concat(Array(6).fill('')).slice(0, 6);
    setOtp(newOtp);
    
    if (pasteData.length < 6) {
      inputRefs.current[pasteData.length - 1]?.focus();
    } else {
      inputRefs.current[5].focus();
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const otpCode = otp.join('');
    if (otpCode.length !== 6) return;
    
    setIsLoading(true);
    await new Promise(resolve => setTimeout(resolve, 1500));
    console.log('OTP submitted:', otpCode);
    setIsLoading(false);
    navigate('/reset-password');
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const resendOTP = () => {
    setTimeLeft(120);
    console.log('Resend OTP');
  };

  return (
    <AuthCardLayout>
      <div className="space-y-6">
        {/* Icon */}
        <div className="flex justify-center">
          <div className="w-16 h-16 rounded-full bg-[#10b981]/10 flex items-center justify-center">
            <Mail className="w-8 h-8 text-[#10b981]" />
          </div>
        </div>

        {/* Title */}
        <div className="text-center">
          <h2 className="text-2xl font-bold text-white mb-2">Xác thực OTP</h2>
          <p className="text-gray-400 text-sm">
            Chúng tôi đã gửi mã xác nhận 6 chữ số đến địa chỉ email của bạn
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          {/* OTP Input Fields */}
          <div className="flex justify-center gap-3 mb-6">
            {otp.map((digit, index) => (
              <input
                key={index}
                ref={(el) => (inputRefs.current[index] = el)}
                type="text"
                inputMode="numeric"
                maxLength={1}
                value={digit}
                onChange={(e) => handleChange(index, e.target.value.replace(/\D/g, ''))}
                onKeyDown={(e) => handleKeyDown(index, e)}
                onFocus={() => setFocusedIndex(index)}
                onPaste={handlePaste}
                className={`w-12 h-14 text-center text-xl font-bold bg-[#0b1116] border rounded-xl text-white focus:outline-none transition-all ${
                  focusedIndex === index 
                    ? 'border-[#10b981] ring-2 ring-[#10b981]/30' 
                    : 'border-gray-700 hover:border-gray-600'
                }`}
              />
            ))}
          </div>

          {/* Timer */}
          <div className="text-center mb-6">
            <span className="text-sm text-gray-400">THỜI GIAN HIỆU LỰC: </span>
            <span className={`text-sm font-semibold ${timeLeft <= 30 ? 'text-red-400' : 'text-[#10b981]'}`}>
              {formatTime(timeLeft)}
            </span>
          </div>

          {/* Buttons */}
          <div className="space-y-3">
            <button
              type="submit"
              disabled={isLoading || otp.join('').length !== 6}
              className="w-full bg-[#10b981] hover:bg-[#059669] text-white font-semibold py-3.5 px-4 rounded-xl transition-all duration-200 hover:shadow-[0_0_20px_rgba(16,185,129,0.4)] disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
            >
              {isLoading ? (
                <>
                  <Loader2 className="h-5 w-5 animate-spin" />
                  Đang xác nhận...
                </>
              ) : (
                'Xác nhận'
              )}
            </button>

            <button
              type="button"
              onClick={() => navigate('/forgot-password')}
              className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-[#0b1116] border border-gray-700 hover:border-gray-600 rounded-xl text-gray-300 font-medium transition-all"
            >
              <ArrowLeft className="w-4 h-4" />
              Quay lại
            </button>
          </div>

          {/* Resend */}
          <div className="text-center mt-6">
            <p className="text-gray-400 text-sm">
              Bạn không nhận được mã?{' '}
              {timeLeft === 0 ? (
                <button 
                  type="button"
                  onClick={resendOTP}
                  className="text-[#10b981] hover:text-[#059669] font-semibold"
                >
                  Gửi lại mã
                </button>
              ) : (
                <span className="text-gray-500">Chờ {formatTime(timeLeft)} để gửi lại</span>
              )}
            </p>
          </div>
        </form>
      </div>
    </AuthCardLayout>
  );
};

export default OTPVerificationPage;