class UserDraft {
  static final UserDraft _instance = UserDraft._internal();
  factory UserDraft() => _instance;
  UserDraft._internal();

  String fullName = '';
  DateTime? dob;
  String gender = 'male';
  double height = 170.0;
  double currentWeight = 65.0;
  String activityLevel = 'lightly_active';
  int age = 25;
  int? dailyCalorieTarget;

  // Các thông tin mục tiêu
  String goalType = 'maintain';
  double targetWeight = 65.0;

  String? targetDate; // ISO string, ví dụ: "2024-12-31T00:00:00Z"
  void printData() {
    print("--- USER DRAFT DATA ---");
    print("Gender: $gender, Age: $age");
    print("Height: $height, Weight: $currentWeight");
    print("Goal: $goalType, Target: $targetWeight");
  }
}
