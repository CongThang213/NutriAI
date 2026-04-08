import axios from 'axios';
import { clearTokens, getAccessToken, getRefreshToken, setTokens } from './tokenStorage';

const API_BASE_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';
const REQUEST_TIMEOUT_MS = 15000;

export const publicClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: REQUEST_TIMEOUT_MS,
});

export const authClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: REQUEST_TIMEOUT_MS,
});

export const getApiErrorMessage = (error, fallbackMessage = 'Co loi xay ra. Vui long thu lai.') => {
  const detail = error?.response?.data?.detail;

  if (typeof detail === 'string' && detail.trim()) {
    return detail;
  }

  if (Array.isArray(detail) && detail.length > 0) {
    return detail
      .map((entry) => entry?.msg)
      .filter(Boolean)
      .join(', ');
  }

  return fallbackMessage;
};

authClient.interceptors.request.use((config) => {
  const accessToken = getAccessToken();

  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }

  return config;
});

let inFlightRefreshPromise = null;

const refreshAccessToken = async () => {
  const refreshToken = getRefreshToken();

  if (!refreshToken) {
    throw new Error('Missing refresh token');
  }

  const response = await publicClient.post('/auth/refresh', {
    refresh_token: refreshToken,
  });

  const nextAccessToken = response.data?.access_token;
  const nextRefreshToken = response.data?.refresh_token;

  if (!nextAccessToken || !nextRefreshToken) {
    throw new Error('Invalid refresh token response');
  }

  setTokens({
    accessToken: nextAccessToken,
    refreshToken: nextRefreshToken,
  });

  return nextAccessToken;
};

authClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error?.config;

    if (!originalRequest || error?.response?.status !== 401 || originalRequest._retry) {
      return Promise.reject(error);
    }

    originalRequest._retry = true;

    try {
      if (!inFlightRefreshPromise) {
        inFlightRefreshPromise = refreshAccessToken().finally(() => {
          inFlightRefreshPromise = null;
        });
      }

      const refreshedAccessToken = await inFlightRefreshPromise;
      originalRequest.headers.Authorization = `Bearer ${refreshedAccessToken}`;
      return authClient(originalRequest);
    } catch (refreshError) {
      clearTokens();
      return Promise.reject(refreshError);
    }
  }
);
