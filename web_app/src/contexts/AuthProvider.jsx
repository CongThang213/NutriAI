import { useCallback, useEffect, useMemo, useState } from 'react';
import { AuthContext } from './AuthContext';
import { getAccessToken, clearTokens } from '../api/tokenStorage';
import { getCurrentUserApi, loginApi, registerApi, logoutApi } from '../api/authApi';

const toUiUser = (apiUser) => {
  if (!apiUser) return null;

  return {
    id: apiUser.user_id,
    name: apiUser.full_name || apiUser.email,
    email: apiUser.email,
    isAdmin: Boolean(apiUser.is_admin),
    avatar: null,
    profile: apiUser.profile || null,
    activeGoal: apiUser.active_goal || null,
  };
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [isLoadingAuth, setIsLoadingAuth] = useState(true);

  const bootstrapAuth = useCallback(async () => {
    const token = getAccessToken();

    if (!token) {
      setIsLoadingAuth(false);
      return;
    }

    try {
      const me = await getCurrentUserApi();
      setUser(toUiUser(me));
    } catch {
      clearTokens();
      setUser(null);
    } finally {
      setIsLoadingAuth(false);
    }
  }, []);

  useEffect(() => {
    bootstrapAuth();
  }, [bootstrapAuth]);

  const login = useCallback(async (credentials) => {
    const result = await loginApi(credentials);
    setUser(toUiUser(result.user));
    return result.user;
  }, []);

  const register = useCallback(async (payload) => {
    return registerApi(payload);
  }, []);

  const logout = useCallback(async () => {
    try {
      await logoutApi();
    } catch {
      // ignore network errors
    } finally {
      clearTokens();
      setUser(null);
    }
  }, []);

  const value = useMemo(
    () => ({
      user,
      isLoadingAuth,
      isAuthenticated: Boolean(user),
      login,
      register,
      logout,
      refreshMe: bootstrapAuth,
    }),
    [user, isLoadingAuth, login, register, logout, bootstrapAuth]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
