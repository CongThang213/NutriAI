import { authClient, publicClient } from './httpClient';
import { setTokens } from './tokenStorage';

export const registerApi = async ({ email, password, fullName }) => {
  const response = await publicClient.post('/api/v1/auth/register', {
    email,
    password,
    full_name: fullName,
  });

  return response.data;
};

export const loginApi = async ({ email, password }) => {
  const tokenResponse = await publicClient.post('/api/v1/auth/login', {
    email,
    password,
  });

  setTokens({
    accessToken: tokenResponse.data.access_token,
    refreshToken: tokenResponse.data.refresh_token,
  });

  const me = await authClient.get('/api/v1/auth/me');

  return {
    tokens: tokenResponse.data,
    user: me.data,
  };
};

export const getCurrentUserApi = async () => {
  const response = await authClient.get('/api/v1/auth/me');
  return response.data;
};

export const logoutApi = async () => {
  try {
    const response = await authClient.post('/api/v1/auth/logout');
    return response.data;
  } finally {
    setTokens({ accessToken: '', refreshToken: '' });
  }
};

export const changePasswordApi = async ({ currentPassword, newPassword }) => {
  const response = await authClient.post('/api/v1/auth/change-password', {
    current_password: currentPassword,
    new_password: newPassword,
  });
  return response.data;
};
