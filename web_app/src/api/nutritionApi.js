import { authClient } from './httpClient';

/**
 * Unified nutrition search across both raw foods and prepared recipes.
 *
 * @param {Object} payload - { query, limit, threshold, item_types, return_top_k }
 * @returns {Promise<Object>} Search candidates and match statistics
 */
export const searchNutritionApi = async (payload) => {
  const response = await authClient.post('/api/v1/nutrition/search', payload);
  return response.data;
};

/**
 * Calculate macros and calories for a selected food or recipe portion.
 *
 * @param {Object} payload - { item_id, item_type, portion_grams, query }
 * @returns {Promise<Object>} Authoritative nutrition values calculated by backend
 */
export const calculateNutritionApi = async (payload) => {
  const response = await authClient.post('/api/v1/nutrition/calculate-nutrition', payload);
  return response.data;
};
