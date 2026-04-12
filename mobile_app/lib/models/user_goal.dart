class UserGoalResponse {
  final String goalId;
  final String goalType;
  final int dailyCalorieTarget;
  final int proteinTargetG;
  final int carbsTargetG;
  final int fatTargetG;
  final double targetWeightKg;

  UserGoalResponse({
    required this.goalId,
    required this.goalType,
    required this.dailyCalorieTarget,
    required this.proteinTargetG,
    required this.carbsTargetG,
    required this.fatTargetG,
    required this.targetWeightKg,
  });

  factory UserGoalResponse.fromJson(Map<String, dynamic> json) {
    return UserGoalResponse(
      goalId: json['goal_id'],
      goalType: json['goal_type'],
      dailyCalorieTarget: json['daily_calorie_target'],
      proteinTargetG: json['protein_target_g'],
      carbsTargetG: json['carbs_target_g'],
      fatTargetG: json['fat_target_g'],
      targetWeightKg: json['target_weight_kg'].toDouble(),
    );
  }
}