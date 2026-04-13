import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:demo/services/api_service.dart';
import 'MealPlan_pages.dart';

class GenerateMealPlanScreen extends StatefulWidget {
  const GenerateMealPlanScreen({super.key});

  @override
  State<GenerateMealPlanScreen> createState() => _GenerateMealPlanScreenState();
}

class _GenerateMealPlanScreenState extends State<GenerateMealPlanScreen> {
  // Trạng thái (State)
  int _selectedDuration = 7;
  double _budget = 100000;
  String _selectedCookingTime = '30 phút';
  bool _isLoading = false;
  final List<String> _cookingTimeOptions = [
    '15 phút',
    '30 phút',
    '45 phút',
    'Trên 1 tiếng',
  ];

  final List<String> _preferences = [
    'Việt Nam',
    'Á',
    'Âu',
    'Dễ nấu',
    'Ít dầu mỡ',
    'Chay',
  ];
  final Set<String> _selectedPreferences = {'Việt Nam', 'Dễ nấu'};

  bool _useAvailableIngredients = true;

  final Color _primaryColor = const Color(0xFF6366F1); // Indigo 500

  @override
  Widget build(BuildContext context) {
    // Định dạng tiền tệ
    final currencyFormatter = NumberFormat.currency(
      locale: 'vi_VN',
      symbol: 'VNĐ',
    );

    return Scaffold(
      backgroundColor: Theme.of(context).colorScheme.surface,
      appBar: AppBar(
        automaticallyImplyLeading: false,
        leading: null,
        title: const Text(
          'Tạo kế hoạch mới',
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        centerTitle: false,
        elevation: 0,
        backgroundColor: Colors.transparent,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.only(
          left: 20,
          right: 20,
          top: 8,
          bottom: 100,
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _buildSectionHeader(
              Icons.calendar_today,
              'Thời gian',
              _primaryColor,
            ),
            const SizedBox(height: 12),
            _buildDurationSelection(),

            const SizedBox(height: 24),
            _buildSectionHeader(
              Icons.savings,
              'Ngân sách (tùy chọn)',
              Colors.orange,
            ),
            const SizedBox(height: 12),
            _buildBudgetSection(currencyFormatter),

            const SizedBox(height: 24),
            _buildSectionHeader(
              Icons.schedule,
              'Thời gian nấu tối đa',
              Colors.blue,
            ),
            const SizedBox(height: 12),
            _buildCookingTimeDropdown(),

            const SizedBox(height: 24),
            _buildSectionHeader(
              Icons.restaurant_menu,
              'Sở thích',
              Colors.purple,
            ),
            const SizedBox(height: 12),
            _buildPreferencesChips(),

            const SizedBox(height: 24),
            _buildIngredientToggle(),

            const SizedBox(height: 24),
            _buildInfoBanner(),
          ],
        ),
      ),
      bottomNavigationBar: _buildBottomActions(),
    );
  }

  Widget _buildSectionHeader(IconData icon, String title, Color iconColor) {
    return Row(
      children: [
        Icon(icon, color: iconColor, size: 22),
        const SizedBox(width: 8),
        Text(
          title,
          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
        ),
      ],
    );
  }

  Widget _buildDurationSelection() {
    return Column(
      children: [3, 5, 7].map((days) {
        final isSelected = _selectedDuration == days;
        final isRecommended = days == 7;

        return Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: InkWell(
            onTap: () => setState(() => _selectedDuration = days),
            borderRadius: BorderRadius.circular(16),
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 200),
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
              decoration: BoxDecoration(
                color: isSelected
                    ? _primaryColor.withOpacity(0.08)
                    : Theme.of(context).cardColor,
                borderRadius: BorderRadius.circular(16),
                border: Border.all(
                  color: isSelected
                      ? _primaryColor
                      : Colors.grey.withOpacity(0.3),
                  width: isSelected ? 2 : 1,
                ),
              ),
              child: Row(
                children: [
                  Radio<int>(
                    value: days,
                    groupValue: _selectedDuration,
                    activeColor: _primaryColor,
                    onChanged: (value) {
                      if (value != null)
                        setState(() => _selectedDuration = value);
                    },
                  ),
                  Text(
                    '$days ngày',
                    style: TextStyle(
                      fontWeight: FontWeight.w600,
                      color: isSelected ? _primaryColor : null,
                    ),
                  ),
                  if (isRecommended) ...[
                    const Spacer(),
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 10,
                        vertical: 4,
                      ),
                      decoration: BoxDecoration(
                        color: _primaryColor,
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: const Text(
                        'Khuyến nghị',
                        style: TextStyle(
                          color: Colors.white,
                          fontSize: 12,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ),
        );
      }).toList(),
    );
  }

  Widget _buildBudgetSection(NumberFormat formatter) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Theme.of(context).cardColor,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.grey.withOpacity(0.3)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Text(
                'Mức chi / ngày',
                style: TextStyle(color: Colors.grey.shade600, fontSize: 14),
              ),
              Text(
                formatter.format(_budget),
                style: TextStyle(
                  color: _primaryColor,
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          SliderTheme(
            data: SliderTheme.of(context).copyWith(
              activeTrackColor: _primaryColor,
              inactiveTrackColor: Colors.grey.shade200,
              thumbColor: _primaryColor,
              overlayColor: _primaryColor.withOpacity(0.2),
              trackHeight: 6.0,
            ),
            child: Slider(
              value: _budget,
              min: 50000,
              max: 500000,
              divisions: 45,
              onChanged: (value) => setState(() => _budget = value),
            ),
          ),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                '50k',
                style: TextStyle(color: Colors.grey.shade500, fontSize: 12),
              ),
              Text(
                '500k',
                style: TextStyle(color: Colors.grey.shade500, fontSize: 12),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildCookingTimeDropdown() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16),
      decoration: BoxDecoration(
        color: Theme.of(context).cardColor,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.grey.withOpacity(0.3)),
      ),
      child: DropdownButtonHideUnderline(
        child: DropdownButton<String>(
          value: _selectedCookingTime,
          isExpanded: true,
          icon: const Icon(Icons.expand_more, color: Colors.grey),
          items: _cookingTimeOptions.map((String value) {
            return DropdownMenuItem<String>(value: value, child: Text(value));
          }).toList(),
          onChanged: (newValue) {
            if (newValue != null)
              setState(() => _selectedCookingTime = newValue);
          },
        ),
      ),
    );
  }

  Widget _buildPreferencesChips() {
    return Wrap(
      spacing: 8.0,
      runSpacing: 12.0,
      children: _preferences.map((pref) {
        final isSelected = _selectedPreferences.contains(pref);
        return FilterChip(
          label: Text(pref),
          selected: isSelected,
          onSelected: (selected) {
            setState(() {
              selected
                  ? _selectedPreferences.add(pref)
                  : _selectedPreferences.remove(pref);
            });
          },
          selectedColor: _primaryColor,
          checkmarkColor: Colors.white,
          labelStyle: TextStyle(
            color: isSelected
                ? Colors.white
                : Theme.of(context).textTheme.bodyMedium?.color,
            fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
          ),
          backgroundColor: Theme.of(context).cardColor,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(20),
            side: BorderSide(
              color: isSelected ? _primaryColor : Colors.grey.withOpacity(0.3),
            ),
          ),
        );
      }).toList(),
    );
  }

  Widget _buildIngredientToggle() {
    return InkWell(
      onTap: () =>
          setState(() => _useAvailableIngredients = !_useAvailableIngredients),
      borderRadius: BorderRadius.circular(16),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: _primaryColor.withOpacity(0.05),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: _primaryColor.withOpacity(0.2)),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SizedBox(
              height: 24,
              width: 24,
              child: Checkbox(
                value: _useAvailableIngredients,
                activeColor: _primaryColor,
                onChanged: (value) {
                  if (value != null)
                    setState(() => _useAvailableIngredients = value);
                },
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Sử dụng nguyên liệu có sẵn',
                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Ưu tiên dùng thực phẩm từ tủ lạnh của bạn để tránh lãng phí.',
                    style: TextStyle(color: Colors.grey.shade600, fontSize: 12),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoBanner() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.blue.shade50,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(Icons.info, color: Colors.blue.shade500, size: 20),
          const SizedBox(width: 12),
          Expanded(
            child: Text(
              'Kế hoạch sẽ được tạo dựa trên mục tiêu dinh dưỡng và sở thích cá nhân của bạn.',
              style: TextStyle(
                color: Colors.blue.shade800,
                fontSize: 13,
                height: 1.4,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildBottomActions() {
    return Container(
      padding: const EdgeInsets.fromLTRB(20, 16, 20, 32),
      decoration: BoxDecoration(
        color: Theme.of(context).scaffoldBackgroundColor,
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 10,
            offset: const Offset(0, -4),
          ),
        ],
      ),
      child: Row(
        children: [
          Expanded(
            flex: 1,
            child: OutlinedButton(
              onPressed: () => Navigator.pop(context),
              style: OutlinedButton.styleFrom(
                padding: const EdgeInsets.symmetric(vertical: 16),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
                side: BorderSide(color: Colors.grey.shade300),
              ),
              child: const Text(
                'Hủy',
                style: TextStyle(
                  color: Colors.black87,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            flex: 2,
            child: ElevatedButton.icon(
              onPressed: _isLoading ? null : _handleGenerateAI,
              icon: _isLoading
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(
                        color: Colors.white,
                        strokeWidth: 2,
                      ),
                    )
                  : const Icon(Icons.smart_toy, color: Colors.white),
              label: Text(
                _isLoading ? 'Đang phân tích...' : 'Tạo với AI',
                style: const TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 16,
                ),
              ),
              style: ElevatedButton.styleFrom(
                backgroundColor: _primaryColor,
                foregroundColor: Colors.white,
                padding: const EdgeInsets.symmetric(vertical: 16),
                elevation: 4,
                shadowColor: _primaryColor.withOpacity(0.5),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Future<void> _handleGenerateAI() async {
    setState(() => _isLoading = true);

    try {
      // 1. Chuyển tags thành List<String> cho đúng chuẩn Backend
      final List<String> tagsList = _selectedPreferences.toList();

      // 2. Xử lý an toàn thời gian nấu tối đa
      int maxTime = 30;
      if (_selectedCookingTime == 'Trên 1 tiếng') {
        maxTime = 60;
      } else {
        maxTime = int.tryParse(_selectedCookingTime.split(' ')[0]) ?? 30;
      }

      // 3. Gọi API Service với đầy đủ tham số
      String timestamp = DateFormat('HH:mm').format(DateTime.now());
      final result = await ApiService().generateSmartMealPlan(
        planName: "Kế hoạch $_selectedDuration ngày ($timestamp)",
        days: _selectedDuration,
        tags: tagsList,
        budget: _budget,
        maxTime: maxTime,
        useAvailableIngredients: _useAvailableIngredients,
      );

      if (!mounted) return;

      if (result['success'] == true) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text("AI đã tạo thực đơn thành công!"),
            backgroundColor: Colors.green,
          ),
        );

        Navigator.pushAndRemoveUntil(
          context,
          MaterialPageRoute(builder: (context) => const MealPlanPages()),
          (route) => false,
        );
      } else {
        // Ném lỗi ra để khối catch bắt lấy
        throw Exception(result['message'] ?? "Không thể tạo kế hoạch");
      }
    } catch (e) {
      if (!mounted) return;

      String errorMsg = e.toString();

      // 💡 XỬ LÝ LỖI 400 - THIẾU MỤC TIÊU (GOAL)
      if (errorMsg.contains("User must have an active goal") ||
          errorMsg.toLowerCase().contains("goal")) {
        showDialog(
          context: context,
          builder: (context) => AlertDialog(
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(20),
            ),
            title: const Row(
              children: [
                Icon(Icons.assignment_late, color: Colors.orange),
                SizedBox(width: 8),
                Text("Thiếu thông tin"),
              ],
            ),
            content: const Text(
              "NutriAI cần biết mục tiêu của bạn (tăng/giảm/giữ cân) để có thể tính toán lượng Calo chính xác cho thực đơn này.",
              style: TextStyle(height: 1.5),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(context),
                child: const Text("Hủy", style: TextStyle(color: Colors.grey)),
              ),
              ElevatedButton(
                onPressed: () {
                  Navigator.pop(context); // Đóng dialog
                  // 🚀 CHUYỂN HƯỚNG TỚI TRANG CHỌN MỤC TIÊU
                  // Chú ý: Bạn cần import class GoalSelectionPages ở đầu file
                  // Navigator.push(
                  //   context,
                  //   MaterialPageRoute(builder: (_) => const GoalSelectionPages())
                  // );
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(
                      content: Text(
                        "Tính năng chuyển trang Mục tiêu đang phát triển!",
                      ),
                    ),
                  );
                },
                style: ElevatedButton.styleFrom(
                  backgroundColor: _primaryColor,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(10),
                  ),
                ),
                child: const Text(
                  "Thiết lập ngay",
                  style: TextStyle(color: Colors.white),
                ),
              ),
            ],
          ),
        );
      } else {
        // Nếu là lỗi mạng, lỗi server khác thì vẫn hiện SnackBar đỏ như cũ
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text("Lỗi: ${errorMsg.replaceAll('Exception: ', '')}"),
            backgroundColor: Colors.red,
            duration: const Duration(seconds: 4),
          ),
        );
      }

      debugPrint("=== GENERATE MEAL PLAN ERROR ===");
      debugPrint(errorMsg);
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }
}
