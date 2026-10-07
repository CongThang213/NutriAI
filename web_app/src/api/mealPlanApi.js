import { authClient } from './httpClient';

/**
 * Fetch all meal plans for current user.
 * @param {Object} [params] - Optional query params ({ active_only, skip, limit })
 */
export async function getAllMealPlansApi(params = {}) {
  const response = await authClient.get('/api/v1/meal-plans', { params });
  return Array.isArray(response.data) ? response.data : [];
}

/**
 * Fetch active meal plan for current user with its items.
 * Returns null if no active plan exists.
 */
export async function getActiveMealPlanApi() {
  const response = await authClient.get('/api/v1/meal-plans/active');
  return response.data;
}

/**
 * Fetch specific meal plan with its items by ID.
 * @param {string} planId
 */
export async function getMealPlanDetailApi(planId) {
  const response = await authClient.get(`/api/v1/meal-plans/${planId}`);
  return response.data;
}

/**
 * Create a new meal plan manually.
 * @param {Object} payload - { plan_name, start_date, end_date, servings, difficulty_level, preferences, is_active }
 */
export async function createMealPlanApi(payload) {
  const response = await authClient.post('/api/v1/meal-plans', payload);
  return response.data;
}

/**
 * Update meal plan metadata or dates.
 * @param {string} planId
 * @param {Object} payload
 */
export async function updateMealPlanApi(planId, payload) {
  const response = await authClient.patch(`/api/v1/meal-plans/${planId}`, payload);
  return response.data;
}

/**
 * Activate a meal plan (deactivates previous active plan).
 * @param {string} planId
 */
export async function activateMealPlanApi(planId) {
  const response = await authClient.post(`/api/v1/meal-plans/${planId}/activate`);
  return response.data;
}

/**
 * Mark a meal plan as completed.
 * @param {string} planId
 */
export async function completeMealPlanApi(planId) {
  const response = await authClient.post(`/api/v1/meal-plans/${planId}/complete`);
  return response.data;
}

/**
 * Delete a meal plan.
 * @param {string} planId
 */
export async function deleteMealPlanApi(planId) {
  await authClient.delete(`/api/v1/meal-plans/${planId}`);
  return true;
}

/**
 * Add an item (Food or Recipe) to a meal plan.
 * @param {string} planId
 * @param {Object} payload - { food_id?, recipe_id?, day_date, meal_type, serving_size_g, quantity, unit, notes }
 */
export async function addMealPlanItemApi(planId, payload) {
  const response = await authClient.post(`/api/v1/meal-plans/${planId}/items`, payload);
  return response.data;
}

/**
 * Update an existing item in a meal plan.
 * @param {string} planId
 * @param {string} itemId
 * @param {Object} payload
 */
export async function updateMealPlanItemApi(planId, itemId, payload) {
  const response = await authClient.patch(`/api/v1/meal-plans/${planId}/items/${itemId}`, payload);
  return response.data;
}

/**
 * Delete an item from a meal plan.
 * @param {string} planId
 * @param {string} itemId
 */
export async function deleteMealPlanItemApi(planId, itemId) {
  await authClient.delete(`/api/v1/meal-plans/${planId}/items/${itemId}`);
  return true;
}

/**
 * AI-like intelligent generation of meal plan.
 * @param {Object} params - { plan_name, days, categories, tags, max_cook_time }
 */
export async function generateMealPlanApi(params) {
  const response = await authClient.post('/api/v1/meal-plans/generate', null, { params });
  return response.data;
}

/**
 * Generate shopping list for the active meal plan.
 */
export async function getActiveMealPlanShoppingListApi() {
  const response = await authClient.get('/api/v1/meal-plans/active/shopping-list');
  return response.data;
}

/**
 * Generate shopping list for a meal plan.
 * @param {string} planId
 */
export async function getMealPlanShoppingListApi(planId) {
  const response = await authClient.get(`/api/v1/meal-plans/${planId}/shopping-list`);
  return response.data;
}

/**
 * Analyze nutritional value of a meal plan.
 * @param {string} planId
 */
export async function getMealPlanAnalysisApi(planId) {
  const response = await authClient.get(`/api/v1/meal-plans/${planId}/analysis`);
  return response.data;
}

/**
 * Regenerate meals for a specific day in the plan.
 * @param {string} planId
 * @param {string} targetDate - YYYY-MM-DD
 */
export async function regenerateDayMealPlanApi(planId, targetDate) {
  const response = await authClient.post(`/api/v1/meal-plans/${planId}/regenerate-day`, null, {
    params: { target_date: targetDate },
  });
  return response.data;
}

// ==========================================
// BACKWARD COMPATIBILITY ALIASES
// ==========================================
export const getMealPlan = getMealPlanDetailApi;
export const completeMealPlan = completeMealPlanApi;
export const getAllMealPlans = getAllMealPlansApi;
