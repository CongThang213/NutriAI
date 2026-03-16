import { apiClient } from './client';
import type { FoodLog, DailySummary } from './types';

export const foodApi = {
  getFoods: async (params?: { skip?: number; limit?: number; category?: string }) => {
    const response = await apiClient.get('/foods', { params });
    return response.data;
  },

  searchFoods: async (query: string) => {
    const response = await apiClient.get(`/foods/search`, { params: { q: query } });
    return response.data;
  },

  logMeal: async (data: {
    food_id: string;
    serving_id: string;
    meal_type: string;
    meal_date: string;
    quantity?: number;
  }): Promise<FoodLog> => {
    const response = await apiClient.post('/food-logs/', data);
    return response.data;
  },

  getDailySummary: async (date: string): Promise<DailySummary> => {
    const response = await apiClient.get('/food-logs/summary', { 
      params: { meal_date: date } 
    });
    return response.data;
  },

  getFoodLogs: async (date: string): Promise<FoodLog[]> => {
    const response = await apiClient.get('/food-logs/', { 
      params: { meal_date: date } 
    });
    return response.data;
  },
};
