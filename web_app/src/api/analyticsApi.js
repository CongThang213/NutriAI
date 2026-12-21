import { authClient } from './httpClient';

export const getWeeklySummaryApi = async () => {
  const response = await authClient.get('/api/v1/analytics/weekly-summary');
  return response.data;
};

export const getGoalProgressApi = async () => {
  const response = await authClient.get('/api/v1/analytics/goal-progress');
  return response.data;
};

export const getNutritionTrendsApi = async ({ startDate, endDate, groupBy = 'day' }) => {
  const response = await authClient.get('/api/v1/analytics/nutrition-trends', {
    params: {
      start_date: startDate,
      end_date: endDate,
      group_by: groupBy,
    },
  });

  return response.data;
};

export const getMacroDistributionApi = async (targetDate) => {
  const response = await authClient.get('/api/v1/analytics/macro-distribution', {
    params: {
      target_date: targetDate,
    },
  });

  return response.data;
};

export const getMealPatternsApi = async (days = 7) => {
  const response = await authClient.get('/api/v1/analytics/meal-patterns', {
    params: {
      days,
    },
  });

  return response.data;
};

export const getWeightProgressApi = async (days = 30) => {
  const response = await authClient.get('/api/v1/analytics/weight-progress', {
    params: {
      days,
    },
  });

  return response.data;
};
