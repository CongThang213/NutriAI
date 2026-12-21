import React from 'react';

const AuthSplitLayout = ({ children }) => {
  return (
    <div className="min-h-screen flex bg-cream">
      {/* Left side - Cover Image */}
      <div className="hidden lg:flex lg:w-[40%] relative overflow-hidden">
        {/* Background Image */}
        <div 
          className="absolute inset-0 bg-cover bg-center bg-no-repeat"
          style={{ 
            backgroundImage: `url('https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&q=80&w=1200')` 
          }}
        >
          {/* Dark Overlay */}
          <div className="absolute inset-0 bg-gradient-to-br from-[#0b1116]/90 via-[#0b1116]/70 to-[#10b981]/40"></div>
        </div>
        
        {/* Content Overlay */}
        <div className="relative z-10 flex flex-col justify-center items-start text-slate-800 p-12 w-full">
          <div className="flex items-center gap-3 mb-8">
            <div className="w-10 h-10 bg-[#10b981] rounded-lg flex items-center justify-center text-white font-bold shadow-[0_0_20px_rgba(16,185,129,0.5)]">
              N
            </div>
            <span className="text-2xl font-bold tracking-tight">NutriSmartAI</span>
          </div>
          <h1 className="text-4xl font-bold mb-4 leading-tight">
            Chăm sóc sức khỏe<br/>thông minh mỗi ngày
          </h1>
          <p className="text-lg text-slate-600 max-w-sm">
            AI cá nhân hóa giúp bạn xây dựng chế độ ăn uống và lối sống lành mạnh
          </p>
          
          {/* Feature dots */}
          <div className="mt-12 space-y-4">
            <div className="flex items-center gap-3 text-slate-600">
              <div className="w-8 h-8 rounded-full bg-[#10b981]/20 flex items-center justify-center">
                <svg className="w-4 h-4 text-[#10b981]" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd"/>
                </svg>
              </div>
              <span>Theo dõi dinh dưỡng AI</span>
            </div>
            <div className="flex items-center gap-3 text-slate-600">
              <div className="w-8 h-8 rounded-full bg-[#10b981]/20 flex items-center justify-center">
                <svg className="w-4 h-4 text-[#10b981]" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd"/>
                </svg>
              </div>
              <span>Lập kế hoạch bữa ăn</span>
            </div>
            <div className="flex items-center gap-3 text-slate-600">
              <div className="w-8 h-8 rounded-full bg-[#10b981]/20 flex items-center justify-center">
                <svg className="w-4 h-4 text-[#10b981]" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd"/>
                </svg>
              </div>
              <span>Phân tích sức khỏe</span>
            </div>
          </div>
        </div>
      </div>

      {/* Right side - Form */}
      <div className="w-full lg:w-[60%] flex items-center justify-center p-8 bg-cream">
        <div className="w-full max-w-md">
          {children}
        </div>
      </div>
    </div>
  );
};

export default AuthSplitLayout;