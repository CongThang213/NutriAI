class UserProfileUpdate {
  final double heightCm;
  final String gender;
  final DateTime dateOfBirth;
  final String activityLevel;

  UserProfileUpdate({
    required this.heightCm,
    required this.gender,
    required this.dateOfBirth,
    required this.activityLevel,
  });

  Map<String, dynamic> toJson() => {
    "height_cm": heightCm,
    "gender": gender,
    "date_of_birth": dateOfBirth.toIso8601String().split('T')[0],
    "activity_level": activityLevel,
  };
}

class UserGoalCreate {
  final String goalType;
  final double currentWeightKg;
  final double? targetWeightKg;

  UserGoalCreate({
    required this.goalType,
    required this.currentWeightKg,
    this.targetWeightKg,
  });

  Map<String, dynamic> toJson() => {
    "goal_type": goalType,
    "current_weight_kg": currentWeightKg,
    "target_weight_kg": targetWeightKg,
  };
}