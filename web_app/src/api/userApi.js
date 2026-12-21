import { authClient } from './httpClient';

/**
 * Fetch current user profile with calculated age, bmi, and bmi_category.
 *
 * @returns {Promise<Object>} User profile object
 */
export const getMyProfileApi = async () => {
  const response = await authClient.get('/api/v1/users/me/profile');
  return response.data;
};

/**
 * Update current user profile fields (date_of_birth, gender, height_cm, activity_level, etc.)
 *
 * @param {Object} payload
 * @returns {Promise<Object>} Updated profile object
 */
export const updateMyProfileApi = async (payload) => {
  const response = await authClient.patch('/api/v1/users/me/profile', payload);
  return response.data;
};

/**
 * Fetch current user's active nutrition & weight goal.
 * Returns 404 if no active goal is set.
 *
 * @returns {Promise<Object>} Active goal object
 */
export const getActiveGoalApi = async () => {
  const response = await authClient.get('/api/v1/users/me/goals/active');
  return response.data;
};

/**
 * Create a new user goal. Automatically deactivates old active goals.
 *
 * @param {Object} goalData
 * @returns {Promise<Object>} Created goal object with calculated targets
 */
export const createGoalApi = async (goalData) => {
  const response = await authClient.post('/api/v1/users/me/goals', goalData);
  return response.data;
};

/**
 * Update an existing user goal (partial update).
 *
 * @param {string} goalId
 * @param {Object} goalData
 * @returns {Promise<Object>} Updated goal object
 */
export const updateGoalApi = async (goalId, goalData) => {
  const response = await authClient.patch(`/api/v1/users/me/goals/${goalId}`, goalData);
  return response.data;
};

/**
 * Deactivate a user goal (soft delete).
 *
 * @param {string} goalId
 * @returns {Promise<void>}
 */
export const deleteGoalApi = async (goalId) => {
  await authClient.delete(`/api/v1/users/me/goals/${goalId}`);
};

/**
 * Get all user goals history.
 *
 * @param {boolean} [activeOnly=false]
 * @returns {Promise<Array>} List of user goals
 */
export const getGoalsApi = async (activeOnly = false) => {
  const response = await authClient.get('/api/v1/users/me/goals', {
    params: { active_only: activeOnly },
  });
  return response.data;
};

/**
 * Fetch latest recorded weight log for the user.
 * Returns 404 if no weight logs exist.
 *
 * @returns {Promise<Object>} Latest weight entry
 */
export const getLatestWeightApi = async () => {
  const response = await authClient.get('/api/v1/food-logs/weight/latest');
  return response.data;
};

/**
 * Fetch daily nutrition summary for a specific date.
 *
 * @param {string} mealDate
 * @returns {Promise<Object>} Daily summary
 */
export const getDailySummaryApi = async (mealDate) => {
  const response = await authClient.get('/api/v1/food-logs/summary', {
    params: {
      meal_date: mealDate,
    },
  });
  return response.data;
};

/**
 * Fetch synchronization status between active Goal and WeightLogs (Milestone M14).
 *
 * @returns {Promise<Object>} Goal sync status object
 */
export const getGoalSyncStatusApi = async () => {
  const response = await authClient.get('/api/v1/users/me/goals/active/sync-status');
  return response.data;
};
