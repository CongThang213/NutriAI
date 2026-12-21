import { authClient } from './httpClient';

// ---- Users ----
export const getAdminStatsApi = async () => {
  const { data } = await authClient.get('/api/v1/admin/stats');
  return data;
};

export const listAdminUsersApi = async ({ skip = 0, limit = 20, search, isActive, isAdmin } = {}) => {
  const { data } = await authClient.get('/api/v1/admin/users', {
    params: {
      skip,
      limit,
      ...(search ? { search } : {}),
      ...(typeof isActive === 'boolean' ? { is_active: isActive } : {}),
      ...(typeof isAdmin === 'boolean' ? { is_admin: isAdmin } : {}),
    },
  });
  return data;
};

export const getAdminUserApi = async (userId) => {
  const { data } = await authClient.get(`/api/v1/admin/users/${userId}`);
  return data;
};

export const updateAdminUserStatusApi = async (userId, payload) => {
  const { data } = await authClient.patch(`/api/v1/admin/users/${userId}/status`, payload);
  return data;
};

export const deleteAdminUserApi = async (userId) => {
  await authClient.delete(`/api/v1/admin/users/${userId}`);
};

// ---- Foods ----
export const listAdminFoodsApi = async ({ skip = 0, limit = 20, search } = {}) => {
  if (search) {
    const { data } = await authClient.get('/api/v1/foods/search', { params: { q: search, skip, limit } });
    return data;
  }
  const { data } = await authClient.get('/api/v1/foods', {
    params: { skip, limit, verified_only: false },
  });
  return data;
};

export const createAdminFoodApi = async (payload) => {
  const { data } = await authClient.post('/api/v1/foods', payload);
  return data;
};

export const updateAdminFoodApi = async (foodId, payload) => {
  const { data } = await authClient.patch(`/api/v1/foods/${foodId}`, payload);
  return data;
};

export const deleteAdminFoodApi = async (foodId) => {
  await authClient.delete(`/api/v1/foods/${foodId}`);
};

// ---- Recipes ----
export const listAdminRecipesApi = async ({ skip = 0, limit = 20 } = {}) => {
  const { data } = await authClient.get('/api/v1/recipes', {
    params: { skip, limit, verified_only: false },
  });
  return Array.isArray(data) ? data : [];
};

export const verifyAdminRecipeApi = async (recipeId) => {
  const { data } = await authClient.patch(`/api/v1/recipes/${recipeId}/verify`);
  return data;
};

export const deleteAdminRecipeApi = async (recipeId) => {
  await authClient.delete(`/api/v1/recipes/${recipeId}`);
};

export const updateAdminRecipeApi = async (recipeId, payload) => {
  const { data } = await authClient.patch(`/api/v1/recipes/${recipeId}`, payload);
  return data;
};

export const getAdminRecipeApi = async (recipeId) => {
  const { data } = await authClient.get(`/api/v1/recipes/${recipeId}`);
  return data;
};

export const createAdminRecipeApi = async (payload) => {
  const { data } = await authClient.post('/api/v1/recipes', payload);
  return data;
};
