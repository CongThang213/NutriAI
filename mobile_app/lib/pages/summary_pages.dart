import 'package:demo/pages/login_page.dart';
import 'package:demo/models/user_draft.dart'; // Import UserDraft
import 'package:flutter/material.dart';

class SummaryPages extends StatefulWidget {
  const SummaryPages({super.key});

  @override
  State<SummaryPages> createState() => _SummaryPagesState();
}

class _SummaryPagesState extends State<SummaryPages> {
  late Map<String, dynamic> _summaryData;
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _calculateSummary();
  }

  // Thay vì gọi API, ta tính toán dựa trên UserDraft
  void _calculateSummary() {
    final draft = UserDraft();

    // 0. Ép cân nặng về số nguyên để tính toán gọn gàng
    int weight = draft.currentWeight.round();
    int height = draft.height.round();
    int targetWeight = draft.targetWeight.round();

    // 1. Tính BMR (Dùng số đã làm tròn)
    double bmr;
    if (draft.gender == 'male') {
      bmr = (10 * weight) + (6.25 * height) - (5 * draft.age) + 5;
    } else {
      bmr = (10 * weight) + (6.25 * height) - (5 * draft.age) - 161;
    }

    // 2. Tính TDEE (Dựa trên mức độ vận động)
    double activityMultiplier = 1.2;
    // Lưu ý: Kiểm tra kỹ chuỗi 'lightly_active' hay 'light' cho khớp với UserDraft của bạn
    if (draft.activityLevel == 'lightly_active' ||
        draft.activityLevel == 'light')
      activityMultiplier = 1.375;
    if (draft.activityLevel == 'moderate') activityMultiplier = 1.55;
    if (draft.activityLevel == 'active') activityMultiplier = 1.725;

    double tdee = bmr * activityMultiplier;

    // 3. Điều chỉnh Calo theo mục tiêu
    double dailyCalories = tdee;
    if (draft.goalType == 'weight_loss' || draft.goalType == 'lose') {
      dailyCalories -= 500; // Thâm hụt
    } else if (draft.goalType == 'weight_gain' || draft.goalType == 'gain') {
      dailyCalories += 300; // Thặng dư
    }
    draft.dailyCalorieTarget = dailyCalories.round();

    // 4. Tính Macros (Protein: 30%, Carbs: 45%, Fats: 25%)
    double pRatio, cRatio, fRatio;

    if (draft.goalType == 'weight_loss' || draft.goalType == 'lose') {
      // Giảm cân: Ưu tiên Protein cao để giữ cơ
      pRatio = 0.35; // 35% Protein
      cRatio = 0.40; // 40% Carbs
      fRatio = 0.25; // 25% Fats
    } else if (draft.goalType == 'weight_gain' || draft.goalType == 'gain') {
      // Tăng cân: Cần nhiều Carbs để nạp năng lượng
      pRatio = 0.25; // 25% Protein
      cRatio = 0.55; // 55% Carbs
      fRatio = 0.20; // 20% Fats
    } else {
      // Duy trì/Sức khỏe: Tỷ lệ cân bằng
      pRatio = 0.30; // 30% Protein
      cRatio = 0.45; // 45% Carbs
      fRatio = 0.25; // 25% Fats
    }

    double proteinGrams = (dailyCalories * pRatio) / 4;
    double carbsGrams = (dailyCalories * cRatio) / 4;
    double fatsGrams = (dailyCalories * fRatio) / 9;

    setState(() {
      _summaryData = {
        'goal_type': draft.goalType,
        'p_ratio': (pRatio * 100).round(),
        'c_ratio': (cRatio * 100).round(),
        'f_ratio': (fRatio * 100).round(),
        'target_weight_kg': targetWeight,
        'current_weight_kg': weight,
        'daily_calorie_target': dailyCalories.round(),
        'protein_target_g': proteinGrams.round(),
        'carbs_target_g': carbsGrams.round(),
        'fat_target_g': fatsGrams.round(),
      };
      _isLoading = false;
    });
  }

  static const Color primaryColor = Color(0xFF10B981);
  static const Color bgLight = Color(0xFFF8FAFC);
  static const Color proteinColor = Color(0xFF3B82F6);
  static const Color carbsColor = Color(0xFF10B981);
  static const Color fatsColor = Color(0xFFF59E0B);

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator(color: primaryColor)),
      );
    }

    return Scaffold(
      backgroundColor: bgLight,
      appBar: _buildAppBar(context),
      body: Stack(
        children: [
          SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(24, 8, 24, 160),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _buildHeader(),
                const SizedBox(height: 24),
                _buildPersonalInfoCard(_summaryData),
                const SizedBox(height: 20),
                _buildDailyTargetCard(_summaryData),
                const SizedBox(height: 32),
                _buildMacrosSection(_summaryData),
                const SizedBox(height: 24),
                _buildInfoNote(),
              ],
            ),
          ),
          _buildFooterButtons(context),
        ],
      ),
    );
  }

  // --- GIỮ NGUYÊN CÁC WIDGET UI CỦA BẠN NHƯNG DÙNG _summaryData ---

  PreferredSizeWidget _buildAppBar(BuildContext context) {
    return AppBar(
      backgroundColor: bgLight,
      elevation: 0,
      automaticallyImplyLeading: false,
      centerTitle: true,
      title: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          _buildProgressSegment(isActive: false, isCompleted: true),
          const SizedBox(width: 6),
          _buildProgressSegment(isActive: false, isCompleted: true),
          const SizedBox(width: 6),
          _buildProgressSegment(isActive: false, isCompleted: true),
          const SizedBox(width: 6),
          _buildProgressSegment(isActive: true, isCompleted: false),
        ],
      ),
    );
  }

  Widget _buildProgressSegment({
    required bool isActive,
    required bool isCompleted,
  }) {
    return Container(
      width: isActive ? 32 : 8,
      height: 6,
      decoration: BoxDecoration(
        color: (isActive || isCompleted) ? primaryColor : Colors.grey[200],
        borderRadius: BorderRadius.circular(10),
      ),
    );
  }

  Widget _buildHeader() {
    return Row(
      children: [
        Container(
          width: 32,
          height: 32,
          decoration: BoxDecoration(
            color: primaryColor.withOpacity(0.1),
            borderRadius: BorderRadius.circular(8),
          ),
          child: const Icon(
            Icons.verified_rounded,
            color: primaryColor,
            size: 20,
          ),
        ),
        const SizedBox(width: 12),
        const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              "Xác nhận",
              style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
            ),
            Text(
              "Lộ trình đề xuất dựa trên chỉ số của bạn.",
              style: TextStyle(fontSize: 13, color: Colors.grey),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildPersonalInfoCard(Map<String, dynamic> data) {
    String goalTitle = "Duy trì";
    if (data['goal_type'] == 'weight_loss') goalTitle = "Giảm cân";
    if (data['goal_type'] == 'weight_gain') goalTitle = "Tăng cân";

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Colors.grey[100]!),
      ),
      child: Column(
        children: [
          const Text(
            "THÔNG TIN CÁ NHÂN",
            style: TextStyle(
              fontSize: 10,
              fontWeight: FontWeight.bold,
              color: Colors.grey,
              letterSpacing: 1,
            ),
          ),
          const SizedBox(height: 16),
          GridView.count(
            crossAxisCount: 2,
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            childAspectRatio: 2.5,
            children: [
              _infoItem("Mục tiêu", goalTitle),
              _infoItem("Cân nặng đích", "${data['target_weight_kg']} kg"),
              _infoItem("Cân nặng hiện tại", "${data['current_weight_kg']} kg"),
              _infoItem("Lộ trình", "Đề xuất"),
            ],
          ),
        ],
      ),
    );
  }

  Widget _infoItem(String label, String value) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label.toUpperCase(),
          style: const TextStyle(
            fontSize: 9,
            fontWeight: FontWeight.bold,
            color: Colors.grey,
          ),
        ),
        const SizedBox(height: 2),
        Text(
          value,
          style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
        ),
      ],
    );
  }

  Widget _buildDailyTargetCard(Map<String, dynamic> data) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(vertical: 24, horizontal: 20),
      decoration: BoxDecoration(
        color: primaryColor.withOpacity(0.05),
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: primaryColor.withOpacity(0.1)),
      ),
      child: Column(
        children: [
          const Text(
            "Mục tiêu hàng ngày",
            style: TextStyle(color: Colors.grey, fontWeight: FontWeight.w500),
          ),
          const SizedBox(height: 4),
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            crossAxisAlignment: CrossAxisAlignment.baseline,
            textBaseline: TextBaseline.alphabetic,
            children: [
              Text(
                "${data['daily_calorie_target']}",
                style: const TextStyle(
                  fontSize: 48,
                  fontWeight: FontWeight.w900,
                  color: primaryColor,
                  letterSpacing: -1,
                ),
              ),
              const SizedBox(width: 4),
              const Text(
                "kcal",
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: primaryColor,
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildMacrosSection(Map<String, dynamic> data) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          "TỶ LỆ DINH DƯỠNG (MACROS)",
          style: TextStyle(
            fontSize: 12,
            fontWeight: FontWeight.bold,
            color: Colors.black87,
          ),
        ),
        const SizedBox(height: 16),
        // 1. Thanh Bar co giãn theo tỷ lệ %
        ClipRRect(
          borderRadius: BorderRadius.circular(10),
          child: SizedBox(
            height: 12,
            child: Row(
              children: [
                Expanded(
                  flex: data['p_ratio'],
                  child: Container(color: proteinColor),
                ),
                Expanded(
                  flex: data['c_ratio'],
                  child: Container(color: carbsColor),
                ),
                Expanded(
                  flex: data['f_ratio'],
                  child: Container(color: fatsColor),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        // 2. Các thẻ Card hiển thị chi tiết (Sửa ở đây)
        Row(
          children: [
            _macroCard(
              "Protein",
              "${data['p_ratio']}%",
              "${data['protein_target_g']}g",
              proteinColor,
            ),
            const SizedBox(width: 10),
            _macroCard(
              "Carbs",
              "${data['c_ratio']}%",
              "${data['carbs_target_g']}g",
              carbsColor,
            ),
            const SizedBox(width: 10),
            _macroCard(
              "Fats",
              "${data['f_ratio']}%",
              "${data['fat_target_g']}g",
              fatsColor,
            ),
          ],
        ),
      ],
    );
  }

  Widget _macroCard(String label, String percent, String gram, Color color) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 12),
        decoration: BoxDecoration(
          color: color.withOpacity(0.05),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: color.withOpacity(0.1)),
        ),
        child: Column(
          children: [
            Text(
              label.toUpperCase(),
              style: TextStyle(
                fontSize: 9,
                fontWeight: FontWeight.bold,
                color: color,
              ),
            ),
            const SizedBox(height: 2),
            Text(
              percent,
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
                color: color,
              ),
            ),
            Text(
              gram,
              style: TextStyle(fontSize: 10, color: color.withOpacity(0.8)),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoNote() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.grey[100],
        borderRadius: BorderRadius.circular(16),
      ),
      child: const Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(Icons.info_outline_rounded, color: Colors.grey, size: 18),
          const SizedBox(width: 12),
          Expanded(
            child: Text(
              "Số liệu trên được tính toán dựa trên chỉ số cơ thể của bạn. Bạn có thể điều chỉnh lại sau khi đăng ký.",
              style: TextStyle(fontSize: 12, color: Colors.grey, height: 1.5),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFooterButtons(BuildContext context) {
    return Positioned(
      bottom: 0,
      left: 0,
      right: 0,
      child: Container(
        padding: const EdgeInsets.fromLTRB(24, 12, 24, 32),
        decoration: BoxDecoration(
          color: Colors.white,
          border: Border(top: BorderSide(color: Colors.grey[100]!)),
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(builder: (context) => const LoginPage()),
                  );
                },
                style: ElevatedButton.styleFrom(
                  backgroundColor: primaryColor,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 18),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(20),
                  ),
                ),
                child: const Text(
                  "Tiếp tục đăng ký",
                  style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                ),
              ),
            ),
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: const Text(
                "Quay lại chỉnh sửa",
                style: TextStyle(
                  color: Colors.grey,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
