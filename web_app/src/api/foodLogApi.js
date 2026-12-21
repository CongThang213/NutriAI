import { authClient } from './httpClient';

export const getFoodLogsByDateApi = async (mealDate) => {
  const response = await authClient.get('/api/v1/food-logs/', {
    params: {
      meal_date: mealDate,
    },
  });

  return response.data;
};

export const createFoodLogApi = async (payload) => {
  const response = await authClient.post('/api/v1/food-logs/', payload);
  return response.data;
};

export const updateFoodLogApi = async (logId, payload) => {
  const response = await authClient.patch(`/api/v1/food-logs/${logId}`, payload);
  return response.data;
};

export const deleteFoodLogApi = async (logId) => {
  await authClient.delete(`/api/v1/food-logs/${logId}`);
};

export const getDailySummaryApi = async (mealDate) => {
  const response = await authClient.get('/api/v1/food-logs/summary', {
    params: {
      meal_date: mealDate,
    },
  });
  return response.data;
};
