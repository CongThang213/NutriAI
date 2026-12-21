import axios from 'axios';
import { clearTokens, getAccessToken, getRefreshToken, setTokens } from './tokenStorage';

const rawBackendUrl = import.meta.env.VITE_BACKEND_URL;
const API_BASE_URL = (typeof rawBackendUrl === 'string' && rawBackendUrl.trim())
  ? rawBackendUrl.trim().replace(/\/+$/, '')
  : 'http://127.0.0.1:8000';
const REQUEST_TIMEOUT_MS = 15000;

export const publicClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: REQUEST_TIMEOUT_MS,
});

export const authClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: REQUEST_TIMEOUT_MS,
});

export const getApiErrorMessage = (error, fallbackMessage = 'Có lỗi xảy ra. Vui lòng thử lại.') => {
  const data = error?.response?.data;
  const errorDetails = data?.error?.details;

  if (Array.isArray(errorDetails) && errorDetails.length > 0) {
    return errorDetails
      .map((entry) => entry?.msg)
      .filter(Boolean)
      .join(', ');
  }

  const detail = data?.detail;

  if (Array.isArray(detail) && detail.length > 0) {
    return detail
      .map((entry) => entry?.msg)
      .filter(Boolean)
      .join(', ');
  }

  if (typeof detail === 'string' && detail.trim()) {
    return detail;
  }

  const message = data?.message || data?.error?.message;
  if (typeof message === 'string' && message.trim()) {
    return message;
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

  const response = await publicClient.post('/api/v1/auth/refresh', {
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
