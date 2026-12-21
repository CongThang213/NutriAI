import React from 'react';
import { Link } from 'react-router-dom';
import { AuthHeader, AuthFooter } from '../components/auth/AuthHeader';

const AuthCardLayout = ({ children }) => {
  return (
    <div className="min-h-screen bg-cream flex flex-col">
      <AuthHeader />
      <div className="flex-1 flex items-center justify-center p-8">
        <div className="w-full max-w-md">
          <div className="bg-white rounded-2xl p-8 border border-slate-200 shadow-xl">
            {children}
          </div>
        </div>
      </div>
      <AuthFooter />
    </div>
  );
};

export default AuthCardLayout;