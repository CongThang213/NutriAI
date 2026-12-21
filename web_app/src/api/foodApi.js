import { authClient } from './httpClient';

export const listFoodsApi = async ({ skip = 0, limit = 20, category, verifiedOnly = true } = {}) => {
  const response = await authClient.get('/api/v1/foods', {
    params: {
      skip,
      limit,
      ...(category ? { category } : {}),
      verified_only: verifiedOnly,
    },
  });

  return response.data;
};

export const searchFoodsApi = async (query, { skip = 0, limit = 20 } = {}) => {
  const response = await authClient.get('/api/v1/foods/search', {
    params: {
      q: query,
      skip,
      limit,
    },
  });

  return response.data;
};

export const getFoodDetailApi = async (foodId) => {
  const response = await authClient.get(`/api/v1/foods/${foodId}`);
  return response.data;
};

export const listFoodCategoriesApi = async () => {
  const response = await authClient.get('/api/v1/foods/categories');
  return response.data;
};
