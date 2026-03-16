
import { authClient } from './httpClient';

// Get meal plan detail
export function getMealPlan(planId) {
  return authClient.get(`/api/v1/meal-plans/${planId}`).then((response) => response.data);
}

// Mark meal plan as completed
export function completeMealPlan(planId) {
  return authClient.patch(`/api/v1/meal-plans/${planId}/complete`).then((response) => response.data);
}

// Get all meal plans
export function getAllMealPlans() {
  return authClient.get('/api/v1/meal-plans').then((response) => response.data);
}
