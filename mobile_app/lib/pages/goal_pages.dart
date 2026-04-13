import 'package:demo/pages/summary_pages.dart';
import 'package:flutter/material.dart';
import 'package:demo/models/user_draft.dart';

class GoalSelectionPages extends StatefulWidget {
  const GoalSelectionPages({super.key});

  @override
  State<GoalSelectionPages> createState() => _GoalSelectionPagesState();
}

class _GoalSelectionPagesState extends State<GoalSelectionPages> {
  final TextEditingController _targetWeightController = TextEditingController();
  final TextEditingController _durationController = TextEditingController();
  final TextEditingController _allergyController = TextEditingController();

  String _selectedGoal = 'lose';
  String _durationUnit = 'tuần';
  bool _hasAllergy = false;
  bool _hasSpecialDiet = false;
  bool _hasHealthIssue = false;

  // --- THÊM BIẾN LƯU LỖI ---
  String? _errorMessage;

  final Color primaryColor = const Color(0xFF10B981);
  final Color bgLight = const Color(0xFFF9FAFB);

  @override
  void initState() {
    super.initState();
    _updateSuggestedWeight('lose');

    // Lắng nghe sự kiện người dùng gõ phím để xóa dòng báo lỗi
    _targetWeightController.addListener(_clearError);
    _durationController.addListener(_clearError);
  }

  @override
  void dispose() {
    _targetWeightController.dispose();
    _durationController.dispose();
    _allergyController.dispose();
    super.dispose();
  }

  void _clearError() {
    if (_errorMessage != null) {
      setState(() {
        _errorMessage = null;
      });
    }
  }

  // --- LOGIC TÍNH TOÁN GỢI Ý ---

  void _updateSuggestedWeight(String goalId) {
    final draft = UserDraft();
    double currentWeight = draft.currentWeight; // Giả sử là 63.0
    double heightInMeters = draft.height / 100;
    double suggestedWeight = currentWeight;

    // Tính cân nặng tương ứng với BMI lý tưởng (21.7)
    double idealWeight = 21.7 * (heightInMeters * heightInMeters);

    switch (goalId) {
      case 'lose':
        suggestedWeight = idealWeight;
        if (suggestedWeight >= currentWeight) {
          suggestedWeight = currentWeight * 0.95;
        }
        if (suggestedWeight < currentWeight * 0.85) {
          suggestedWeight = currentWeight * 0.85;
        }
        _durationController.text = "8";
        break;

      case 'gain':
        suggestedWeight = idealWeight;
        if (suggestedWeight <= currentWeight) {
          suggestedWeight = currentWeight * 1.05;
        }
        _durationController.text = "12";
        break;

      case 'maintain':
      case 'health':
        suggestedWeight = currentWeight;
        _durationController.text = "4";
        break;
    }

    setState(() {
      _targetWeightController.text = suggestedWeight.toStringAsFixed(1);
      _selectedGoal = goalId;
      _errorMessage = null; // Xóa lỗi cũ khi đổi mục tiêu
    });
  }

  // --- LOGIC VALIDATION (GIỐNG BACKEND) ---
  bool _validateGoal() {
    final targetStr = _targetWeightController.text;
    final durationStr = _durationController.text;

    if (targetStr.isEmpty || durationStr.isEmpty) {
      setState(
        () => _errorMessage = "Vui lòng nhập đầy đủ cân nặng và thời gian.",
      );
      return false;
    }

    final targetWeight = double.tryParse(targetStr);
    final duration = int.tryParse(durationStr);
    final currentWeight = UserDraft().currentWeight;

    if (targetWeight == null || duration == null || duration <= 0) {
      setState(() => _errorMessage = "Vui lòng nhập số hợp lệ.");
      return false;
    }

    // Quy đổi thời gian ra số tuần
    double weeks = _durationUnit == 'tuần'
        ? duration.toDouble()
        : duration * 4.0;
    double delta = targetWeight - currentWeight;

    // 1. Kiểm tra logic chiều hướng (Giảm phải < hiện tại, Tăng phải > hiện tại)
    if (_selectedGoal == 'lose' && delta >= 0) {
      setState(
        () => _errorMessage =
            "Mục tiêu giảm cân yêu cầu cân nặng đích phải NHỎ HƠN cân nặng hiện tại.",
      );
      return false;
    }

    if (_selectedGoal == 'gain' && delta <= 0) {
      setState(
        () => _errorMessage =
            "Mục tiêu tăng cân yêu cầu cân nặng đích phải LỚN HƠN cân nặng hiện tại.",
      );
      return false;
    }

    // 2. Kiểm tra tốc độ an toàn (Max 1.5kg / tuần)
    if (delta.abs() > 0.05) {
      double kgPerWeek = delta.abs() / weeks;
      if (kgPerWeek > 1.5) {
        setState(
          () => _errorMessage =
              "Mục tiêu quá nhanh! Để đảm bảo an toàn sức khỏe, tốc độ thay đổi không nên vượt quá 1.5kg/tuần.",
        );
        return false;
      }
    }

    setState(() => _errorMessage = null);
    return true;
  }

  // --- XỬ LÝ SỰ KIỆN ---

  Future<void> _handleContinue() async {
    if (!_validateGoal()) return;

    final Map<String, String> goalMapping = {
      'lose': 'weight_loss',
      'gain': 'weight_gain',
      'maintain': 'maintain',
      'health': 'healthy_lifestyle',
    };

    final targetWeight =
        double.tryParse(_targetWeightController.text)?.round().toDouble() ??
        UserDraft().currentWeight.roundToDouble();

    // 💡 TÍNH TOÁN NGÀY ĐÍCH (TARGET DATE)
    final duration = int.tryParse(_durationController.text) ?? 4;
    int totalDays = _durationUnit == 'tuần' ? duration * 7 : duration * 30;
    String targetDateStr = DateTime.now()
        .add(Duration(days: totalDays))
        .toIso8601String()
        .split('T')[0];

    // Lưu vào Singleton UserDraft
    final draft = UserDraft();
    draft.goalType = goalMapping[_selectedGoal] ?? 'maintain';
    draft.targetWeight = targetWeight;

    // 💡 THÊM DÒNG NÀY (Nhớ đảm bảo class UserDraft có thuộc tính targetDate)
    draft.targetDate = targetDateStr;

    debugPrint(
      "Đã lưu nháp mục tiêu: ${draft.goalType} - Đích: $targetWeight kg - Ngày: $targetDateStr",
    );

    if (!mounted) return;
    Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => const SummaryPages()),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: bgLight,
      appBar: _buildAppBar(),
      body: Stack(
        children: [
          SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(24, 8, 24, 150),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _buildHeader(),
                const SizedBox(height: 24),
                _buildGoalList(),
                const SizedBox(height: 32),
                _buildGoalDetails(),
                const SizedBox(height: 32),
                _buildExtraSettings(),
              ],
            ),
          ),
          _buildFooterButtons(),
        ],
      ),
    );
  }

  // --- CÁC WIDGET COMPONENT KHÁC GIỮ NGUYÊN ... ---
  // (Tôi chỉ cập nhật phần _buildGoalDetails để hiện dòng lỗi)

  Widget _buildGoalDetails() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          "CHI TIẾT MỤC TIÊU",
          style: TextStyle(
            fontSize: 12,
            fontWeight: FontWeight.bold,
            color: Colors.grey,
            letterSpacing: 1,
          ),
        ),
        const SizedBox(height: 16),
        Row(
          children: [
            Expanded(
              child: _buildInputField(
                "Cân nặng đích",
                _targetWeightController,
                "kg",
              ),
            ),
            const SizedBox(width: 16),
            Expanded(child: _buildDurationField()),
          ],
        ),
        // HIỂN THỊ DÒNG CHỮ LỖI MÀU ĐỎ TẠI ĐÂY NẾU CÓ LỖI
        if (_errorMessage != null) ...[
          const SizedBox(height: 12),
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Colors.red[50],
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: Colors.red[200]!),
            ),
            child: Row(
              children: [
                const Icon(Icons.error_outline, color: Colors.red, size: 20),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    _errorMessage!,
                    style: const TextStyle(color: Colors.red, fontSize: 13),
                  ),
                ),
              ],
            ),
          ),
        ],
      ],
    );
  }

  // ... (Tất cả các Widget bên dưới như _buildAppBar, _buildInputField, _buildDurationField, _buildExtraSettings, _toggleCard, _buildFooterButtons, _inputBorder giữ nguyên y hệt code của bạn)

  PreferredSizeWidget _buildAppBar() {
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
          _buildProgressSegment(isActive: true, isCompleted: false),
          const SizedBox(width: 6),
          _buildProgressSegment(isActive: false, isCompleted: false),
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
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          "Mục tiêu của bạn là gì?",
          style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 8),
        Text(
          "Chọn mục tiêu phù hợp nhất để NutriAI cá nhân hóa thực đơn cho bạn.",
          style: TextStyle(fontSize: 14, color: Colors.grey[500], height: 1.5),
        ),
      ],
    );
  }

  Widget _buildGoalList() {
    return Column(
      children: [
        _goalItem(
          id: 'lose',
          title: "Giảm cân",
          subtitle: "Giảm mỡ và cải thiện vóc dáng",
          icon: Icons.trending_down,
          iconBg: Colors.red[50]!,
          iconColor: Colors.red,
        ),
        const SizedBox(height: 12),
        _goalItem(
          id: 'gain',
          title: "Tăng cân",
          subtitle: "Tăng cơ bắp và khối lượng",
          icon: Icons.trending_up,
          iconBg: Colors.blue[50]!,
          iconColor: Colors.blue,
        ),
        const SizedBox(height: 12),
        _goalItem(
          id: 'maintain',
          title: "Duy trì",
          subtitle: "Giữ vững cân nặng hiện tại",
          icon: Icons.straight,
          iconBg: Colors.amber[50]!,
          iconColor: Colors.amber,
        ),
        const SizedBox(height: 12),
        _goalItem(
          id: 'health',
          title: "Sống khỏe",
          subtitle: "Cải thiện sức khỏe tổng quát",
          icon: Icons.favorite_border,
          iconBg: Colors.green[50]!,
          iconColor: Colors.green,
        ),
      ],
    );
  }

  Widget _goalItem({
    required String id,
    required String title,
    required String subtitle,
    required IconData icon,
    required Color iconBg,
    required Color iconColor,
  }) {
    bool isSelected = _selectedGoal == id;
    return InkWell(
      onTap: () => _updateSuggestedWeight(id),
      borderRadius: BorderRadius.circular(16),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: isSelected ? primaryColor.withOpacity(0.05) : Colors.white,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(
            color: isSelected ? primaryColor : Colors.grey[200]!,
            width: isSelected ? 2 : 1,
          ),
        ),
        child: Row(
          children: [
            Container(
              width: 48,
              height: 48,
              decoration: BoxDecoration(
                color: iconBg,
                borderRadius: BorderRadius.circular(12),
              ),
              child: Icon(icon, color: iconColor),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(
                      fontWeight: FontWeight.bold,
                      fontSize: 16,
                    ),
                  ),
                  Text(
                    subtitle,
                    style: TextStyle(fontSize: 13, color: Colors.grey[500]),
                  ),
                ],
              ),
            ),
            if (isSelected)
              Icon(Icons.check_circle, color: primaryColor)
            else
              Icon(Icons.circle_outlined, color: Colors.grey[300]),
          ],
        ),
      ),
    );
  }

  Widget _buildInputField(
    String label,
    TextEditingController controller,
    String unit,
  ) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w500),
        ),
        const SizedBox(height: 8),
        TextField(
          controller: controller,
          keyboardType: const TextInputType.numberWithOptions(decimal: true),
          decoration: InputDecoration(
            suffixText: unit,
            filled: true,
            fillColor: Colors.white,
            border: _inputBorder(),
            enabledBorder: _inputBorder(),
            focusedBorder: _inputBorder(color: primaryColor),
          ),
        ),
      ],
    );
  }

  Widget _buildDurationField() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          "Thời gian",
          style: TextStyle(fontSize: 14, fontWeight: FontWeight.w500),
        ),
        const SizedBox(height: 8),
        TextField(
          controller: _durationController,
          keyboardType: TextInputType.number,
          decoration: InputDecoration(
            suffixIcon: Padding(
              padding: const EdgeInsets.only(right: 8.0),
              child: DropdownButtonHideUnderline(
                child: DropdownButton<String>(
                  value: _durationUnit,
                  items: ['tuần', 'tháng']
                      .map(
                        (e) => DropdownMenuItem(
                          value: e,
                          child: Text(e, style: const TextStyle(fontSize: 13)),
                        ),
                      )
                      .toList(),
                  onChanged: (v) {
                    setState(() {
                      _durationUnit = v!;
                      _clearError(); // Xóa lỗi khi đổi đơn vị
                    });
                  },
                ),
              ),
            ),
            filled: true,
            fillColor: Colors.white,
            border: _inputBorder(),
            enabledBorder: _inputBorder(),
            focusedBorder: _inputBorder(color: primaryColor),
          ),
        ),
      ],
    );
  }

  Widget _buildExtraSettings() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          "CÀI ĐẶT BỔ SUNG (TÙY CHỌN)",
          style: TextStyle(
            fontSize: 12,
            fontWeight: FontWeight.bold,
            color: Colors.grey,
            letterSpacing: 1,
          ),
        ),
        const SizedBox(height: 16),
        _toggleCard(
          "Tôi có dị ứng thực phẩm",
          Icons.warning_amber_rounded,
          Colors.orange,
          _hasAllergy,
          (val) => setState(() => _hasAllergy = val),
          showInput: _hasAllergy,
          inputHint: "Ví dụ: Đậu phộng, Hải sản...",
          controller: _allergyController,
        ),
        const SizedBox(height: 12),
        _toggleCard(
          "Chế độ ăn đặc biệt (Chay...)",
          Icons.restaurant_menu,
          Colors.indigo,
          _hasSpecialDiet,
          (val) => setState(() => _hasSpecialDiet = val),
        ),
        const SizedBox(height: 12),
        _toggleCard(
          "Vấn đề sức khỏe (Tiểu đường...)",
          Icons.monitor_heart_outlined,
          Colors.teal,
          _hasHealthIssue,
          (val) => setState(() => _hasHealthIssue = val),
        ),
      ],
    );
  }

  Widget _toggleCard(
    String title,
    IconData icon,
    Color color,
    bool value,
    Function(bool) onChanged, {
    bool showInput = false,
    String? inputHint,
    TextEditingController? controller,
  }) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.grey[200]!),
      ),
      child: Column(
        children: [
          Row(
            children: [
              Container(
                width: 32,
                height: 32,
                decoration: BoxDecoration(
                  color: color.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Icon(icon, color: color, size: 20),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  title,
                  style: const TextStyle(fontWeight: FontWeight.w500),
                ),
              ),
              Switch(
                value: value,
                onChanged: onChanged,
                activeTrackColor: primaryColor,
              ),
            ],
          ),
          if (showInput) ...[
            const SizedBox(height: 12),
            TextField(
              controller: controller,
              decoration: InputDecoration(
                hintText: inputHint,
                hintStyle: const TextStyle(fontSize: 13),
                filled: true,
                fillColor: bgLight,
                contentPadding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 10,
                ),
                border: _inputBorder(radius: 12),
                enabledBorder: _inputBorder(radius: 12),
                focusedBorder: _inputBorder(radius: 12, color: primaryColor),
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildFooterButtons() {
    return Positioned(
      bottom: 0,
      left: 0,
      right: 0,
      child: Container(
        padding: const EdgeInsets.all(24),
        decoration: BoxDecoration(
          color: Colors.white,
          border: Border(top: BorderSide(color: Colors.grey[200]!)),
        ),
        child: Row(
          children: [
            Expanded(
              child: OutlinedButton(
                onPressed: () => Navigator.pop(context),
                style: OutlinedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(16),
                  ),
                ),
                child: const Text("Quay lại"),
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              flex: 2,
              child: ElevatedButton(
                onPressed: _handleContinue,
                style: ElevatedButton.styleFrom(
                  backgroundColor: primaryColor,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(16),
                  ),
                ),
                child: const Text(
                  "Tiếp tục",
                  style: TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  OutlineInputBorder _inputBorder({Color? color, double radius = 16}) {
    return OutlineInputBorder(
      borderRadius: BorderRadius.circular(radius),
      borderSide: BorderSide(
        color: color ?? Colors.grey[200]!,
        width: color != null ? 2 : 1,
      ),
    );
  }
}
