import React from 'react';
import { Link } from 'react-router-dom';
import { AuthHeader, AuthFooter } from '../components/auth/AuthHeader';

const AuthCardLayout = ({ children }) => {
  return (
    <div className="min-h-screen bg-[#0b1116] flex flex-col">
      <AuthHeader />
      <div className="flex-1 flex items-center justify-center p-8">
        <div className="w-full max-w-md">
          <div className="bg-[#141c24] rounded-2xl p-8 border border-gray-800 shadow-xl">
            {children}
          </div>
        </div>
      </div>
      <AuthFooter />
    </div>
  );
};

export default AuthCardLayout;