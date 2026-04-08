import { authClient } from './httpClient';

export const getMyProfileApi = async () => {
  const response = await authClient.get('/users/me/profile');
  return response.data;
};

export const updateMyProfileApi = async (payload) => {
  const response = await authClient.patch('/users/me/profile', payload);
  return response.data;
};

export const getActiveGoalApi = async () => {
  const response = await authClient.get('/users/me/goals/active');
  return response.data;
};

export const getLatestWeightApi = async () => {
  const response = await authClient.get('/food-logs/weight/latest');
  return response.data;
};

export const getDailySummaryApi = async (mealDate) => {
  const response = await authClient.get('/food-logs/summary', {
    params: {
      meal_date: mealDate,
    },
  });
  return response.data;
};
