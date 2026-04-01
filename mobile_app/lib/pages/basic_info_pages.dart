import 'package:demo/pages/goal_pages.dart';
import 'package:flutter/material.dart';
import 'package:demo/models/user_draft.dart';

class BasicInfoPages extends StatefulWidget {
  const BasicInfoPages({super.key});

  @override
  State<BasicInfoPages> createState() => _BasicInfoScreenState();
}

class _BasicInfoScreenState extends State<BasicInfoPages> {
  final TextEditingController _nameController = TextEditingController();
  DateTime? _selectedDate;
  String _selectedGender = 'male';
  double _height = 170.0;
  double _weight = 65.0;
  String _activityLevel = 'lightly_active';

  final Color primaryColor = const Color(0xFF10B981);
  final Color bgLight = const Color(0xFFF9FAFB);

  void _handleContinue() {
    // 1. Kiểm tra bắt buộc: Phải nhập tên và chọn ngày sinh
    if (_nameController.text.trim().isEmpty) {
      _showSnackBar("Vui lòng nhập họ và tên");
      return;
    }
    if (_selectedDate == null) {
      _showSnackBar("Vui lòng chọn ngày sinh");
      return;
    }

    // 2. Lưu dữ liệu vào bản nháp (Singleton)
    final draft = UserDraft();
    draft.fullName = _nameController.text.trim();
    draft.dob = _selectedDate;
    draft.gender = _selectedGender;
    draft.height = _height;
    draft.currentWeight = _weight;
    draft.activityLevel = _activityLevel;

    // In ra console để kiểm tra
    draft.printData();

    // 3. Chuyển sang màn hình chọn Mục tiêu (Goal Page)
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (context) =>
            const GoalSelectionPages(), // Đảm bảo đã import đúng class này
      ),
    );
  }

  void _showSnackBar(String message) {
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: bgLight,
      appBar: _buildAppBar(),
      body: Stack(
        children: [
          SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(24, 8, 24, 120),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _buildHeader(),
                const SizedBox(height: 32),
                _buildNameField(),
                const SizedBox(height: 24),
                _buildDatePicker(),
                const SizedBox(height: 24),
                _buildGenderSelector(),
                const SizedBox(height: 24),
                _buildSliderCard("Chiều cao", _height, 100, 250, "cm", (val) {
                  setState(() => _height = val);
                }),
                const SizedBox(height: 16),
                _buildSliderCard("Cân nặng hiện tại", _weight, 30, 200, "kg", (
                  val,
                ) {
                  setState(() => _weight = val);
                }),
                const SizedBox(height: 24),
                _buildActivityLevelDropdown(),
              ],
            ),
          ),
          _buildFooterButtons(),
        ],
      ),
    );
  }

  PreferredSizeWidget _buildAppBar() {
    return AppBar(
      backgroundColor: bgLight,
      elevation: 0,
      automaticallyImplyLeading: false,
      centerTitle: true,
      title: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          _buildProgressDot(isActive: false, opacity: 0.2),
          const SizedBox(width: 4),
          _buildProgressDot(isActive: true),
          const SizedBox(width: 4),
          _buildProgressDot(isActive: false),
          const SizedBox(width: 4),
          _buildProgressDot(isActive: false),
        ],
      ),
    );
  }

  Widget _buildProgressDot({required bool isActive, double opacity = 1.0}) {
    return Container(
      width: 32,
      height: 6,
      decoration: BoxDecoration(
        color: isActive
            ? primaryColor
            : (Colors.grey[300]!.withOpacity(opacity)),
        borderRadius: BorderRadius.circular(10),
      ),
    );
  }

  Widget _buildHeader() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text(
          "Thông tin cơ bản",
          style: TextStyle(
            fontSize: 24,
            fontWeight: FontWeight.bold,
            color: Colors.black,
          ),
        ),
        const SizedBox(height: 8),
        Text(
          "Giúp NutriAI hiểu rõ hơn về cơ thể bạn để tính toán lộ trình phù hợp.",
          style: TextStyle(fontSize: 14, color: Colors.grey[500]),
        ),
      ],
    );
  }

  Widget _buildNameField() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildLabel("Họ và tên"),
        const SizedBox(height: 6),
        TextField(
          controller: _nameController,
          decoration: _inputDecoration("Nhập tên của bạn"),
        ),
      ],
    );
  }

  Widget _buildDatePicker() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildLabel("Ngày sinh"),
        const SizedBox(height: 6),
        InkWell(
          onTap: () async {
            DateTime? picked = await showDatePicker(
              context: context,
              initialDate: DateTime(2000),
              firstDate: DateTime(1950),
              lastDate: DateTime.now(),
            );
            if (picked != null) setState(() => _selectedDate = picked);
          },
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
            decoration: _boxDecoration(),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(
                  _selectedDate == null
                      ? "Chọn ngày sinh"
                      : "${_selectedDate!.day}/${_selectedDate!.month}/${_selectedDate!.year}",
                  style: TextStyle(
                    color: _selectedDate == null
                        ? Colors.grey[400]
                        : Colors.black,
                  ),
                ),
                Icon(Icons.calendar_month_outlined, color: Colors.grey[400]),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildGenderSelector() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildLabel("Giới tính"),
        const SizedBox(height: 6),
        Row(
          children: [
            _genderItem("Nam", Icons.male, 'male'),
            const SizedBox(width: 12),
            _genderItem("Nữ", Icons.female, 'female'),
            const SizedBox(width: 12),
            _genderItem("Khác", Icons.transgender, 'other'),
          ],
        ),
      ],
    );
  }

  Widget _genderItem(String label, IconData icon, String value) {
    bool isSelected = _selectedGender == value;
    return Expanded(
      child: InkWell(
        onTap: () => setState(() => _selectedGender = value),
        child: Container(
          padding: const EdgeInsets.symmetric(vertical: 16),
          decoration: BoxDecoration(
            color: isSelected ? primaryColor.withOpacity(0.05) : Colors.white,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(
              color: isSelected ? primaryColor : Colors.grey[200]!,
            ),
          ),
          child: Column(
            children: [
              Icon(icon, color: isSelected ? primaryColor : Colors.grey[500]),
              const SizedBox(height: 4),
              Text(
                label,
                style: TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.bold,
                  color: isSelected ? primaryColor : Colors.black,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSliderCard(
    String title,
    double value,
    double min,
    double max,
    String unit,
    Function(double) onChanged,
  ) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: _boxDecoration(),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text(
                title,
                style: const TextStyle(
                  fontWeight: FontWeight.w500,
                  color: Colors.black87,
                ),
              ),
              RichText(
                text: TextSpan(
                  children: [
                    TextSpan(
                      text: value.toInt().toString(),
                      style: TextStyle(
                        fontSize: 24,
                        fontWeight: FontWeight.bold,
                        color: primaryColor,
                      ),
                    ),
                    const TextSpan(text: " "),
                    TextSpan(
                      text: unit,
                      style: const TextStyle(
                        fontSize: 14,
                        color: Colors.grey,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          SliderTheme(
            data: SliderTheme.of(context).copyWith(
              activeTrackColor: primaryColor,
              inactiveTrackColor: Colors.grey[200],
              thumbColor: primaryColor,
              overlayColor: primaryColor.withOpacity(0.1),
              trackHeight: 6,
              thumbShape: const RoundSliderThumbShape(
                enabledThumbRadius: 12,
                elevation: 4,
              ),
            ),
            child: Slider(
              value: value,
              min: min,
              max: max,
              onChanged: onChanged,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildActivityLevelDropdown() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildLabel("Mức độ hoạt động"),
        const SizedBox(height: 6),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 16),
          decoration: _boxDecoration(),
          child: DropdownButtonHideUnderline(
            child: DropdownButton<String>(
              value: _activityLevel,
              isExpanded: true,
              items: const [
                DropdownMenuItem(
                  value: 'sedentary',
                  child: Text("Ít vận động"),
                ),
                DropdownMenuItem(
                  value: 'lightly_active',
                  child: Text("Nhẹ nhàng (1-3 buổi/tuần)"),
                ),
                DropdownMenuItem(
                  value: 'moderately_active',
                  child: Text("Trung bình (3-5 buổi/tuần)"),
                ),
                DropdownMenuItem(
                  value: 'very_active',
                  child: Text("Năng động (6-7 buổi/tuần)"),
                ),
              ],
              onChanged: (val) => setState(() => _activityLevel = val!),
            ),
          ),
        ),
      ],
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
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [bgLight.withOpacity(0), bgLight],
          ),
        ),
        child: Row(
          children: [
            Expanded(
              flex: 1,
              child: OutlinedButton(
                onPressed: () => Navigator.pop(context),
                style: OutlinedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  side: BorderSide(color: Colors.grey[200]!),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(16),
                  ),
                  backgroundColor: Colors.white,
                ),
                child: const Text(
                  "Quay lại",
                  style: TextStyle(
                    color: Colors.grey,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              flex: 2,
              child: ElevatedButton(
                onPressed: _handleContinue,
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  backgroundColor: primaryColor,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(16),
                  ),
                ),
                child: const Text(
                  "Tiếp tục",
                  style: TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                    fontSize: 16,
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildLabel(String text) {
    return Padding(
      padding: const EdgeInsets.only(left: 4),
      child: RichText(
        text: TextSpan(
          text: text,
          style: const TextStyle(
            color: Colors.black87,
            fontWeight: FontWeight.w500,
            fontSize: 14,
          ),
          children: const [
            TextSpan(
              text: " *",
              style: TextStyle(color: Colors.red),
            ),
          ],
        ),
      ),
    );
  }

  InputDecoration _inputDecoration(String hint) {
    return InputDecoration(
      hintText: hint,
      hintStyle: TextStyle(color: Colors.grey[400]),
      filled: true,
      fillColor: Colors.white,
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(16),
        borderSide: BorderSide(color: Colors.grey[200]!),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(16),
        borderSide: BorderSide(color: Colors.grey[200]!),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(16),
        borderSide: BorderSide(color: primaryColor, width: 2),
      ),
    );
  }

  BoxDecoration _boxDecoration() {
    return BoxDecoration(
      color: Colors.white,
      borderRadius: BorderRadius.circular(16),
      border: Border.all(color: Colors.grey[200]!),
      boxShadow: [
        BoxShadow(
          color: Colors.black.withOpacity(0.02),
          blurRadius: 4,
          offset: const Offset(0, 2),
        ),
      ],
    );
  }
}
