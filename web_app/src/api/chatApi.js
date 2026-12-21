import { authClient, getApiErrorMessage } from './httpClient';

/**
 * Send question/message to AI Nutritionist chatbot with RAG.
 *
 * @param {Object} payload - { question: string, session_id?: string, top_k?: number }
 * @returns {Promise<Object>}
 */
export const sendChatMessageApi = async (payload) => {
  const response = await authClient.post('/api/v1/chat/message', payload);
  return response.data;
};

/**
 * Get user chat history.
 *
 * @param {Object} params - { limit?: number, offset?: number, session_id?: string }
 * @returns {Promise<Array>}
 */
export const getChatHistoryApi = async (params = {}) => {
  const response = await authClient.get('/api/v1/chat/history', { params });
  return response.data;
};

/**
 * Get top extracted keywords from chat history.
 *
 * @param {Object} params - { limit?: number }
 * @returns {Promise<Object>}
 */
export const getChatKeywordsApi = async (params = {}) => {
  const response = await authClient.get('/api/v1/chat/keywords', { params });
  return response.data;
};

/**
 * Check AI chatbot health & connectivity.
 *
 * @returns {Promise<Object>}
 */
export const getChatHealthApi = async () => {
  const response = await authClient.get('/api/v1/chat/health');
  return response.data;
};

/**
 * Get smart nutrition reminders & hydration nudges.
 *
 * @returns {Promise<Object>}
 */
export const getChatRemindersApi = async () => {
  const response = await authClient.get('/api/v1/chat/reminder/');
  return response.data;
};

export { getApiErrorMessage };

/**
 * Today's water intake summary.
 *
 * @returns {Promise<Object>} { total_water_ml, daily_target_ml, completion_percent, remaining_ml, ... }
 */
export const getWaterSummaryApi = async () => {
  const response = await authClient.get('/api/v1/chat/water-summary');
  return response.data;
};

/**
 * Log a water intake.
 *
 * @param {number} amountMl
 * @returns {Promise<Object>} { total_water_ml, daily_target_ml, remaining_ml, message }
 */
export const addWaterLogApi = async (amountMl) => {
  const response = await authClient.post('/api/v1/chat/water-log', { amount_ml: amountMl });
  return response.data;
};
