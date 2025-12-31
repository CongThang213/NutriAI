export interface User {
  user_id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  is_admin: boolean;
  email_verified: boolean;
  created_at: string;
  last_login: string | null;
}

export interface UserProfile {
  profile_id: string;
  user_id: string;
  date_of_birth: string | null;
  gender: 'male' | 'female' | 'other' | null;
  height_cm: number | null;
  activity_level: string | null;
  bmi?: number;
  bmi_category?: string;
  age?: number;
}

export interface UserGoal {
  goal_id: string;
  user_id: string;
  goal_type: 'weight_loss' | 'weight_gain' | 'maintain' | 'healthy_lifestyle';
  current_weight_kg: number;
  target_weight_kg: number | null;
  target_date: string | null;
  daily_calorie_target: number | null;
  protein_target_g: number | null;
  carbs_target_g: number | null;
  fat_target_g: number | null;
  is_active: boolean;
}

export interface Food {
  food_id: string;
  name_vi: string;
  name_en: string | null;
  category: string;
  calories_per_100g: number;
  protein_per_100g: number;
  carbs_per_100g: number;
  fat_per_100g: number;
  is_verified: boolean;
}

export interface FoodLog {
  log_id: string;
  food_name: string;
  serving_size_g: number;
  quantity: number;
  calories: number;
  protein_g: number;
  carbs_g: number;
  fat_g: number;
  meal_type: 'breakfast' | 'lunch' | 'dinner' | 'snack';
  meal_date: string;
  meal_time: string | null;
  notes: string | null;
}

export interface DailySummary {
  date: string;
  total_calories: number;
  total_protein_g: number;
  total_carbs_g: number;
  total_fat_g: number;
  meal_count: number;
  meals_breakdown: Record<string, number>;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  password: string;
  full_name?: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface WeightLog {
  weight_log_id: string; 
  user_id: string;      
  weight_kg: number;   
  measured_date: string; 
  created_at: string;   
  notes?: string | null;
}