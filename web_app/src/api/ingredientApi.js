import { authClient } from './httpClient';

/**
 * Match raw ingredient text against NutriAI's verified Food database.
 * Supports both single ingredient string (`query`) and batch list (`ingredients`).
 *
 * @param {Object} payload - Matching payload
 * @param {string} [payload.query] - Single raw ingredient string (e.g. "200g thịt lợn nạc")
 * @param {string[]} [payload.ingredients] - Array of raw ingredient strings for batch matching
 * @param {number} [payload.limit=3] - Maximum candidates to return per item (1-10)
 * @param {number} [payload.threshold=65] - Similarity acceptance threshold (0-100)
 * @returns {Promise<{
 *   total_items: number,
 *   matched_count: number,
 *   execution_time_ms: number,
 *   results: Array<{
 *     raw_text: string,
 *     cleaned_text: string,
 *     matched: boolean,
 *     confidence: "EXACT" | "HIGH" | "MEDIUM" | "LOW" | "NONE",
 *     best_match: Object | null,
 *     candidates: Array<Object>
 *   }>
 * }>} Match results with canonical food candidates and nutritional profile
 */
export const matchIngredientsApi = async (payload) => {
  const response = await authClient.post('/api/v1/ingredients/match', payload);
  return response.data;
};
