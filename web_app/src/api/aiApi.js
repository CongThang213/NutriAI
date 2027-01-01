import axios from 'axios';
import { attachAuthInterceptors } from './httpClient';

const rawAiUrl = import.meta.env.VITE_AI_SERVICE_URL;
const AI_BASE_URL = (typeof rawAiUrl === 'string' && rawAiUrl.trim())
  ? rawAiUrl.trim().replace(/\/+$/, '')
  : 'http://127.0.0.1:8001';
const REQUEST_TIMEOUT_MS = 45000;

export const aiClient = axios.create({
  baseURL: AI_BASE_URL,
  timeout: REQUEST_TIMEOUT_MS,
});

attachAuthInterceptors(aiClient);

/**
 * Format friendly error messages from AI service responses.
 *
 * @param {Error} error
 * @param {string} fallbackMessage
 * @returns {string}
 */
export const getAiErrorMessage = (error, fallbackMessage = 'Có lỗi xảy ra khi kết nối tới dịch vụ AI.') => {
  if (error?.code === 'ECONNABORTED' || error?.message?.includes('timeout')) {
    return 'Yêu cầu xử lý AI quá thời gian chờ (hơn 45 giây). Vui lòng thử lại với ảnh nhỏ hơn hoặc kiểm tra kết nối mạng.';
  }

  const data = error?.response?.data;
  const detail = data?.detail;

  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((entry) => entry?.msg || entry).filter(Boolean).join(', ');
  }

  if (typeof detail === 'string' && detail.trim()) {
    return detail;
  }

  const message = data?.message || data?.error?.message;
  if (typeof message === 'string' && message.trim()) {
    return message;
  }

  if (error?.response?.status === 429) {
    return 'Dịch vụ AI đang giới hạn tần suất yêu cầu (Rate Limit). Vui lòng đợi 1 phút và thử lại.';
  }

  if (error?.response?.status === 503) {
    return 'Dịch vụ Gemini AI hiện không khả dụng. Vui lòng thử lại sau.';
  }

  return fallbackMessage;
};

/**
 * Phân tích ảnh món ăn bằng Gemini Vision AI.
 *
 * @param {FormData} formData - Chứa file 'image' và 'user_hint' (optional)
 * @returns {Promise<Object>} Kết quả nhận diện món ăn từ Gemini Vision
 */
export const analyzeFoodVisionApi = async (formData) => {
  const response = await aiClient.post('/vision/analyze', formData);
  return response.data;
};

/**
 * Tính toán dinh dưỡng cho khẩu phần món ăn đã nhận diện từ Vision.
 *
 * @param {Object} payload - { vision_context, preset_id, portion_grams, quantity }
 * @returns {Promise<Object>} Kết quả dinh dưỡng cho khẩu phần được chọn
 */
export const calculateVisionNutritionApi = async (payload) => {
  const response = await aiClient.post('/vision/calculate-nutrition', payload);
  return response.data;
};

/**
 * Tìm kiếm thông minh thực phẩm và công thức (Fuzzy Search).
 *
 * @param {Object} params - { query, return_top_k, limit, threshold, item_types }
 * @returns {Promise<Object>} Danh sách hoặc kết quả khớp nhất
 */
export const searchNutritionAiApi = async (params) => {
  const response = await aiClient.post('/nutrition/search', params);
  return response.data;
};

/**
 * Tính toán dinh dưỡng cho khối lượng / khẩu phần chỉ định.
 *
 * @param {Object} params - { query, portion_grams, item_id, item_type, food_id, recipe_id }
 * @returns {Promise<Object>} Kết quả dinh dưỡng được tính toán từ backend
 */
export const calculateNutritionAiApi = async (params) => {
  const response = await aiClient.post('/nutrition/calculate-nutrition', params);
  return response.data;
};

/**
 * Kiểm tra trạng thái hoạt động của dịch vụ Vision AI.
 *
 * @returns {Promise<Object>}
 */
export const getVisionHealthApi = async () => {
  const response = await aiClient.get('/vision/health');
  return response.data;
};
