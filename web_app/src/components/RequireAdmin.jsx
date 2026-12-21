import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/useAuth';

// Chỉ cho phép tài khoản admin; backend vẫn kiểm tra require_admin ở mọi API.
const RequireAdmin = ({ children }) => {
  const { isAuthenticated, user } = useAuth();
  const location = useLocation();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }

  if (!user?.isAdmin) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

export default RequireAdmin;
