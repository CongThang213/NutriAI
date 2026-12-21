import { authClient } from './httpClient';

/**
 * Fetch recipe list with pagination and optional filters.
 *
 * @param {Object} options
 * @param {number} [options.skip=0]
 * @param {number} [options.limit=12]
 * @param {string} [options.category]
 * @param {string} [options.difficulty]
 * @param {boolean} [options.verifiedOnly=false]
 * @returns {Promise<Array>} Array of recipe items
 */
export const listRecipesApi = async ({
  skip = 0,
  limit = 12,
  category,
  difficulty,
  verifiedOnly = false,
} = {}) => {
  const response = await authClient.get('/api/v1/recipes', {
    params: {
      skip,
      limit,
      ...(category ? { category } : {}),
      ...(difficulty ? { difficulty } : {}),
      verified_only: verifiedOnly,
    },
  });

  return Array.isArray(response.data) ? response.data : [];
};

/**
 * Fuzzy search recipes by name or keywords.
 * Note: Backend search uses top-k ranking and does not take a skip parameter.
 *
 * @param {string} query
 * @param {Object} [options]
 * @param {number} [options.limit=20]
 * @returns {Promise<Array>} Array of matching recipes
 */
export const searchRecipesApi = async (query, { limit = 20 } = {}) => {
  const response = await authClient.get('/api/v1/recipes/search', {
    params: {
      q: query,
      limit,
    },
  });

  return Array.isArray(response.data) ? response.data : [];
};

/**
 * Fetch list of distinct recipe categories.
 *
 * @returns {Promise<Array<string>>} Array of category names
 */
export const listRecipeCategoriesApi = async () => {
  const response = await authClient.get('/api/v1/recipes/categories');
  return Array.isArray(response.data) ? response.data : [];
};

/**
 * Fetch detailed recipe info including ingredients, steps, and user favorite status.
 *
 * @param {string} recipeId
 * @returns {Promise<Object>} Detailed recipe object
 */
export const getRecipeDetailApi = async (recipeId) => {
  const response = await authClient.get(`/api/v1/recipes/${recipeId}`);
  return response.data;
};

/**
 * Add a recipe to user's favorites.
 *
 * @param {string} recipeId
 * @param {string|null} [notes=null]
 * @returns {Promise<Object>} Created favorite record
 */
export const addRecipeFavoriteApi = async (recipeId, notes = null) => {
  const payload = notes ? { notes } : {};
  const response = await authClient.post(`/api/v1/recipes/${recipeId}/favorite`, payload);
  return response.data;
};

/**
 * Remove a recipe from user's favorites.
 *
 * @param {string} recipeId
 * @returns {Promise<void>}
 */
export const removeRecipeFavoriteApi = async (recipeId) => {
  await authClient.delete(`/api/v1/recipes/${recipeId}/favorite`);
};

/**
 * Get current user's favorited recipes.
 *
 * @param {Object} [options]
 * @param {number} [options.skip=0]
 * @param {number} [options.limit=20]
 * @returns {Promise<Array>} Array of favorited recipes
 */
export const getMyFavoritesApi = async ({ skip = 0, limit = 20 } = {}) => {
  const response = await authClient.get('/api/v1/recipes/favorites/my', {
    params: { skip, limit },
  });

  return Array.isArray(response.data) ? response.data : [];
};
