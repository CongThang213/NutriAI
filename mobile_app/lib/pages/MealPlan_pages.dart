import 'package:flutter/material.dart';
import 'package:percent_indicator/circular_percent_indicator.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:demo/services/api_service.dart'; // Import ApiService

import 'login_page.dart';
import 'analytics_pages.dart';
import 'addFoods_pages.dart';
import 'package:demo/widgets/chat_component.dart';
import 'profile_pages.dart';
import 'package:demo/pages/recipe_list_page.dart';
import 'ai_vision_page.dart';

class MealPlanPages extends StatefulWidget {
  const MealPlanPages({super.key});

  @override
  State<MealPlanPages> createState() => _MealPlanPagesState();
}

class _MealPlanPagesState extends State<MealPlanPages> {
  int _selectedIndex = 0;

  // ==========================================
  // 1. BIẾN TRẠNG THÁI VÀ DỮ LIỆU THẬT
  // ==========================================
  bool _isLoading = true;
  final ApiService _apiService = ApiService();

  int _targetCalories = 2000;
  double _targetProtein = 120;
  double _targetCarbs = 250;
  double _targetFat = 65;

  double _consumedProtein = 0;
  double _consumedCarbs = 0;
  double _consumedFat = 0;

  List<Map<String, dynamic>> _breakfastItems = [];
  List<Map<String, dynamic>> _lunchItems = [];
  List<Map<String, dynamic>> _dinnerItems = [];
  List<Map<String, dynamic>> _snackItems = [];

  Map<String, dynamic> _userInfo = {};
  Map<String, dynamic> _userProfile = {};

  @override
  void initState() {
    super.initState();
    _fetchDashboardData();
  }

  // ==========================================
  // 2. GỌI API & XỬ LÝ LOGIC
  // ==========================================
  Future<void> _fetchDashboardData() async {
    try {
      final results = await Future.wait([
        _apiService.getActiveGoal(),
        _apiService.getActiveMealPlan(),
        _apiService.getUserInfo(),
        _apiService.getUserProfile(),
      ]);

      final goalData = results[0];
      final planData = results[1];
      final infoData = results[2];
      final profileData = results[3];
      if (!mounted) return;

      setState(() {
        if (infoData != null && infoData['success'] == true) {
          _userInfo = infoData['data'] ?? {};
        }
        if (profileData != null && profileData['success'] == true) {
          _userProfile = profileData['data'] ?? {};
        }
        // 1. Cập nhật Mục tiêu Calo (Phần này đang chạy tốt)
        if (goalData != null) {
          _targetCalories = goalData['daily_calorie_target']?.toInt() ?? 2000;
          _targetProtein = (_targetCalories * 0.3) / 4;
          _targetCarbs = (_targetCalories * 0.45) / 4;
          _targetFat = (_targetCalories * 0.25) / 9;
        }

        // Reset dữ liệu cũ
        _breakfastItems.clear();
        _lunchItems.clear();
        _dinnerItems.clear();
        _snackItems.clear();
        _consumedProtein = 0;
        _consumedCarbs = 0;
        _consumedFat = 0;

        // 2. Xử lý món ăn từ API
        if (planData != null && planData['success'] == true) {
          final plan = planData['data'];
          final items = plan['items'] as List<dynamic>? ?? [];

          if (items.isNotEmpty) {
            String todayStr = DateTime.now().toIso8601String().split('T')[0];

            // 💡 LOGIC THÔNG MINH:
            // Ưu tiên ngày hôm nay. Nếu hôm nay không có món nào (do lệch múi giờ),
            // thì tự động lấy ngày đầu tiên của Kế hoạch để hiển thị.
            bool hasToday = items.any(
              (item) =>
                  (item['day_date'] ?? '').toString().split('T')[0] == todayStr,
            );
            String targetDate = hasToday
                ? todayStr
                : (items[0]['day_date'] ?? '').toString().split('T')[0];

            for (var item in items) {
              String itemDate = (item['day_date'] ?? '').toString().split(
                'T',
              )[0];

              // Chỉ lấy món ăn của ngày mục tiêu
              if (itemDate != targetDate) continue;

              String rawNotes = item['notes'] ?? '';
              String foodName = rawNotes.replaceAll('Recipe: ', '');
              if (foodName.isEmpty) foodName = "Món ăn";

              double qty = (item['quantity'] ?? 1.0).toDouble();
              String unit = item['unit'] ?? 'phần';
              int cal = (item['calories'] ?? 0).toInt();

              // Cộng dồn Macro
              _consumedProtein += (item['protein_g'] ?? 0).toDouble();
              _consumedCarbs += (item['carbs_g'] ?? 0).toDouble();
              _consumedFat += (item['fat_g'] ?? 0).toDouble();

              Map<String, dynamic> parsedItem = {
                "name": foodName,
                "amount": "${qty.toStringAsFixed(1)} $unit",
                "cal": cal,
              };

              switch (item['meal_type']) {
                case 'breakfast':
                  _breakfastItems.add(parsedItem);
                  break;
                case 'lunch':
                  _lunchItems.add(parsedItem);
                  break;
                case 'dinner':
                  _dinnerItems.add(parsedItem);
                  break;
                case 'snack':
                  _snackItems.add(parsedItem);
                  break;
              }
            }
          }
        }
        _isLoading = false;
      });
    } catch (e) {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  int _calculateTotal(List<Map<String, dynamic>> items) {
    return items.fold(0, (sum, item) => sum + (item['cal'] as int));
  }

  void _handleLogout(BuildContext context) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(20),
          ),
          title: const Text(
            "Đăng xuất",
            style: TextStyle(fontWeight: FontWeight.bold),
          ),
          content: const Text(
            "Bạn có chắc chắn muốn thoát khỏi ứng dụng không?",
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: const Text("Hủy", style: TextStyle(color: Colors.grey)),
            ),
            ElevatedButton(
              onPressed: () async {
                final prefs = await SharedPreferences.getInstance();
                await prefs.clear();
                Navigator.pushAndRemoveUntil(
                  context,
                  MaterialPageRoute(builder: (_) => const LoginPage()),
                  (route) => false,
                );
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.redAccent,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(10),
                ),
              ),
              child: const Text(
                "Đăng xuất",
                style: TextStyle(color: Colors.white),
              ),
            ),
          ],
        );
      },
    );
  }

  List<Widget> get _pages => [
    _buildMealPlanMainContent(),
    const AddFoodSearchPage(),
    const RecipeListPage(),
    const AnalyticsPages(),
    const AiVisionPage(),
    const ProfilePages(),
  ];

  // ==========================================
  // 3. XÂY DỰNG GIAO DIỆN CHÍNH
  // ==========================================
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      drawer: _buildDrawer(context),
      backgroundColor: const Color(0xFFF8F9FA),
      appBar: AppBar(
        backgroundColor: Colors.white,
        elevation: 0,
        leading: Builder(
          builder: (context) => IconButton(
            icon: const Icon(Icons.menu, color: Colors.grey),
            onPressed: () => Scaffold.of(context).openDrawer(),
          ),
        ),
        title: const Text(
          "NutriAI",
          style: TextStyle(
            color: Color(0xFF27AE60),
            fontWeight: FontWeight.bold,
          ),
        ),
        centerTitle: false,
        actions: [
          // 💡 THÊM NÚT QUÉT ẢNH TRUY CẬP NHANH
          IconButton(
            icon: const Icon(Icons.document_scanner, color: Color(0xFF27AE60)),
            onPressed: () {
              // Bấm vào đây sẽ nhảy sang màn hình AI luôn không cần qua menu
              Navigator.push(
                context,
                MaterialPageRoute(builder: (context) => const AiVisionPage()),
              );
            },
          ),
          const SizedBox(width: 8),
          const Icon(Icons.search, color: Colors.grey),
          const SizedBox(width: 15),
          const Icon(Icons.notifications_none, color: Colors.grey),
          const SizedBox(width: 15),
        ],
      ),
      body: _isLoading
          ? const Center(
              child: CircularProgressIndicator(color: Color(0xFF27AE60)),
            )
          : _pages[_selectedIndex],
      floatingActionButtonLocation: FloatingActionButtonLocation.endFloat,
      floatingActionButton: _selectedIndex == 0
          ? FloatingActionButton(
              backgroundColor: const Color(0xFF10B981),
              child: const Icon(Icons.chat_bubble, color: Colors.white),
              onPressed: () {
                showModalBottomSheet(
                  context: context,
                  isScrollControlled: true,
                  backgroundColor: Colors.transparent,
                  builder: (context) => Padding(
                    padding: EdgeInsets.only(
                      bottom: MediaQuery.of(context).viewInsets.bottom,
                    ),
                    child: Container(
                      height: MediaQuery.of(context).size.height * 0.8,
                      decoration: const BoxDecoration(
                        color: Colors.white,
                        borderRadius: BorderRadius.vertical(
                          top: Radius.circular(25),
                        ),
                      ),
                      child: ClipRRect(
                        borderRadius: const BorderRadius.vertical(
                          top: Radius.circular(25),
                        ),
                        child: ChatComponent(),
                      ),
                    ),
                  ),
                );
              },
            )
          : null,
    );
  }

  Widget _buildMealPlanMainContent() {
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildDateSelector(),
          const SizedBox(height: 20),
          _buildCalorieCard(),
          const SizedBox(height: 25),
          const Text(
            "Kế hoạch bữa ăn hôm nay",
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 15),
          _buildMealCard(
            title: "Bữa Sáng",
            items: _breakfastItems,
            color: Colors.orange,
            icon: Icons.wb_twilight,
          ),
          _buildMealCard(
            title: "Bữa Trưa",
            items: _lunchItems,
            color: Colors.yellow[700]!,
            icon: Icons.wb_sunny,
          ),
          _buildMealCard(
            title: "Bữa Tối",
            items: _dinnerItems,
            color: Colors.blue,
            icon: Icons.nights_stay,
          ),
          _buildMealCard(
            title: "Ăn Phụ",
            items: _snackItems,
            color: Colors.pinkAccent,
            icon: Icons.icecream,
          ),
          const SizedBox(height: 20),
          const Text(
            "Chỉ số nhanh",
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 15),
          _buildQuickStatsSection(),
          const SizedBox(height: 100),
        ],
      ),
    );
  }

  // ==========================================
  // 4. CÁC WIDGET THÀNH PHẦN
  // ==========================================
  Widget _buildDateSelector() {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        IconButton(
          icon: const Icon(Icons.chevron_left, color: Colors.grey),
          onPressed: () {},
        ),
        Column(
          children: [
            const Text(
              "HÔM NAY",
              style: TextStyle(
                color: Color(0xFF27AE60),
                fontWeight: FontWeight.bold,
              ),
            ),
            Container(
              margin: const EdgeInsets.only(top: 4),
              width: 4,
              height: 4,
              decoration: const BoxDecoration(
                color: Color(0xFF27AE60),
                shape: BoxShape.circle,
              ),
            ),
          ],
        ),
        IconButton(
          icon: const Icon(Icons.chevron_right, color: Colors.grey),
          onPressed: () {},
        ),
      ],
    );
  }

  Widget _buildCalorieCard() {
    int consumedCalories =
        _calculateTotal(_breakfastItems) +
        _calculateTotal(_lunchItems) +
        _calculateTotal(_dinnerItems) +
        _calculateTotal(_snackItems);

    int remaining = _targetCalories - consumedCalories;

    // Đảm bảo không bị sập app nếu _targetCalories = 0
    double percent = _targetCalories > 0
        ? (consumedCalories / _targetCalories)
        : 0.0;
    if (percent > 1.0) percent = 1.0;
    if (percent < 0.0) percent = 0.0;

    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(30),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 10,
            offset: const Offset(0, 5),
          ),
        ],
      ),
      child: Column(
        children: [
          CircularPercentIndicator(
            radius: 90.0,
            lineWidth: 15.0,
            percent: percent,
            animation: true,
            animationDuration: 1000,
            circularStrokeCap: CircularStrokeCap.round,
            backgroundColor: const Color(0xFFF0F0F0),
            progressColor: remaining >= 0
                ? const Color(0xFF27AE60)
                : Colors.redAccent,
            center: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(
                  "$consumedCalories",
                  style: const TextStyle(
                    fontSize: 38,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Text(
                  "/ $_targetCalories kcal",
                  style: const TextStyle(color: Colors.grey, fontSize: 14),
                ),
                const SizedBox(height: 10),
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 12,
                    vertical: 6,
                  ),
                  decoration: BoxDecoration(
                    color: remaining >= 0
                        ? const Color(0xFFE8F8F1)
                        : Colors.red.shade50,
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Text(
                    remaining >= 0
                        ? "Còn lại: $remaining"
                        : "Vượt mức: ${-remaining}",
                    style: TextStyle(
                      color: remaining >= 0
                          ? const Color(0xFF27AE60)
                          : Colors.red,
                      fontWeight: FontWeight.bold,
                      fontSize: 12,
                    ),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 30),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              _buildMacroItem(
                "Protein",
                _consumedProtein,
                _targetProtein,
                Colors.blue,
              ),
              _buildMacroItem(
                "Carbs",
                _consumedCarbs,
                _targetCarbs,
                Colors.orange,
              ),
              _buildMacroItem("Fat", _consumedFat, _targetFat, Colors.red),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildMacroItem(
    String label,
    double current,
    double total,
    Color color,
  ) {
    // Tránh lỗi chia cho 0
    double progress = total > 0 ? (current / total) : 0.0;
    if (progress > 1.0) progress = 1.0;
    if (progress < 0.0) progress = 0.0;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            CircleAvatar(radius: 4, backgroundColor: color),
            const SizedBox(width: 5),
            Text(
              label,
              style: const TextStyle(color: Colors.grey, fontSize: 12),
            ),
          ],
        ),
        const SizedBox(height: 8),
        SizedBox(
          width: 90,
          height: 8,
          child: ClipRRect(
            borderRadius: BorderRadius.circular(10),
            child: LinearProgressIndicator(
              value: progress,
              backgroundColor: const Color(0xFFEEEEEE),
              valueColor: AlwaysStoppedAnimation<Color>(color),
            ),
          ),
        ),
        const SizedBox(height: 5),
        Text(
          "${current.toInt()}/${total.toInt()}g",
          style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 12),
        ),
      ],
    );
  }

  Widget _buildMealCard({
    required String title,
    required List<Map<String, dynamic>> items,
    required Color color,
    required IconData icon,
  }) {
    int totalCalories = _calculateTotal(items);
    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
        border: Border(left: BorderSide(color: color, width: 6)),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.03),
            blurRadius: 5,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Column(
        children: [
          ListTile(
            leading: Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: color.withOpacity(0.1),
                shape: BoxShape.circle,
              ),
              child: Icon(icon, color: color, size: 20),
            ),
            title: Text(
              title,
              style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
            ),
            trailing: Text(
              "$totalCalories kcal",
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
          ),
          if (items.isNotEmpty)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              child: Column(
                children: items
                    .map(
                      (item) => Padding(
                        padding: const EdgeInsets.only(bottom: 12),
                        child: Row(
                          children: [
                            const CircleAvatar(
                              radius: 3,
                              backgroundColor: Colors.grey,
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: Text(
                                "${item['name']} ",
                                style: const TextStyle(
                                  color: Colors.black87,
                                  fontWeight: FontWeight.w500,
                                ),
                              ),
                            ),
                            Text(
                              "(${item['amount']})",
                              style: const TextStyle(
                                color: Colors.grey,
                                fontSize: 12,
                              ),
                            ),
                            const SizedBox(width: 12),
                            Text(
                              "${item['cal']} kcal",
                              style: const TextStyle(
                                color: Colors.grey,
                                fontWeight: FontWeight.w500,
                              ),
                            ),
                          ],
                        ),
                      ),
                    )
                    .toList(),
              ),
            )
          else
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 8),
              child: Text(
                "Chưa có món nào",
                style: TextStyle(
                  color: Colors.grey,
                  fontStyle: FontStyle.italic,
                ),
              ),
            ),
          InkWell(
            onTap: () {
              setState(() => _selectedIndex = 1);
            },
            child: Container(
              margin: const EdgeInsets.fromLTRB(16, 0, 16, 16),
              height: 40,
              decoration: BoxDecoration(
                color: Colors.grey.shade50,
                border: Border.all(
                  color: Colors.grey.shade300,
                  style: BorderStyle.solid,
                ),
                borderRadius: BorderRadius.circular(10),
              ),
              child: const Center(
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.add, size: 18, color: Color(0xFF27AE60)),
                    Text(
                      " Thêm món",
                      style: TextStyle(
                        color: Color(0xFF27AE60),
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildQuickStatsSection() {
    return Column(
      children: [
        _buildStatTile(
          Icons.water_drop,
          "Nước uống",
          "4/8 cốc",
          const Color(0xFFE3F2FD),
          Colors.blue,
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: _buildSmallStatTile(
                "Cân nặng",
                "68.5 kg",
                Icons.monitor_weight,
                const Color(0xFFF3E5F5),
                Colors.purple,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildSmallStatTile(
                "Streak",
                "7 ngày",
                Icons.local_fire_department,
                const Color(0xFFFFF3E0),
                Colors.orange,
              ),
            ),
          ],
        ),
      ],
    );
  }

  Widget _buildStatTile(
    IconData icon,
    String title,
    String value,
    Color bg,
    Color iconColor,
  ) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: bg,
              borderRadius: BorderRadius.circular(12),
            ),
            child: Icon(icon, color: iconColor),
          ),
          const SizedBox(width: 15),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: const TextStyle(color: Colors.grey, fontSize: 12),
              ),
              Text(
                value,
                style: const TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 16,
                ),
              ),
            ],
          ),
          const Spacer(),
          IconButton(
            onPressed: () {},
            icon: const Icon(Icons.add_box, color: Colors.blue, size: 30),
          ),
        ],
      ),
    );
  }

  Widget _buildSmallStatTile(
    String title,
    String value,
    IconData icon,
    Color bg,
    Color iconColor,
  ) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: bg,
              borderRadius: BorderRadius.circular(10),
            ),
            child: Icon(icon, color: iconColor, size: 20),
          ),
          const SizedBox(width: 10),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: const TextStyle(color: Colors.grey, fontSize: 11),
              ),
              Text(value, style: const TextStyle(fontWeight: FontWeight.bold)),
            ],
          ),
        ],
      ),
    );
  }

  // ==========================================
  // 5. GIAO DIỆN SIDEBAR (DRAWER)
  // ==========================================
  Widget _buildDrawer(BuildContext context) {
    String fullName = _userInfo['full_name'] ?? "Người dùng NutriAI";
    String? avatarUrl = _userProfile['profile_image_url'];
    return Drawer(
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.only(
          topRight: Radius.circular(20),
          bottomRight: Radius.circular(20),
        ),
      ),
      child: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 16, 16, 24),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Stack(
                    clipBehavior: Clip.none,
                    children: [
                      // 💡 2. Cập nhật Ảnh đại diện (Avatar)
                      Container(
                        width: 56,
                        height: 56,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          color: Colors.grey.shade200,
                          border: Border.all(color: Colors.white, width: 2),
                          boxShadow: [
                            BoxShadow(
                              color: Colors.black.withOpacity(0.1),
                              blurRadius: 5,
                              offset: const Offset(0, 2),
                            ),
                          ],
                        ),
                        child: ClipOval(
                          child: (avatarUrl != null && avatarUrl.isNotEmpty)
                              ? Image.network(
                                  avatarUrl,
                                  fit: BoxFit.cover,
                                  // Hiển thị icon mặc định nếu link ảnh bị lỗi
                                  errorBuilder: (context, error, stackTrace) =>
                                      Icon(
                                        Icons.person,
                                        size: 30,
                                        color: Colors.grey.shade400,
                                      ),
                                )
                              : Icon(
                                  Icons.person,
                                  size: 30,
                                  color: Colors.grey.shade400,
                                ),
                        ),
                      ),
                      Positioned(
                        bottom: -4,
                        right: -4,
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 6,
                            vertical: 2,
                          ),
                          decoration: BoxDecoration(
                            color: const Color(0xFF27AE60),
                            borderRadius: BorderRadius.circular(10),
                            border: Border.all(color: Colors.white, width: 2),
                          ),
                          child: const Text(
                            "PRO",
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 9,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const SizedBox(height: 4),
                        // 💡 3. Hiển thị Tên người dùng
                        Text(
                          fullName,
                          style: const TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: Colors.black87,
                          ),
                          maxLines: 1, // Tránh tên quá dài bị rớt dòng
                          overflow: TextOverflow.ellipsis,
                        ),
                        InkWell(
                          onTap: () {
                            setState(() => _selectedIndex = 5);
                            Navigator.pop(context);
                          },
                          child: Text(
                            "View Profile",
                            style: TextStyle(
                              fontSize: 13,
                              color: Colors.grey.shade500,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                  IconButton(
                    icon: const Icon(Icons.close, color: Colors.grey),
                    onPressed: () => Navigator.pop(context),
                  ),
                ],
              ),
            ),
            Divider(color: Colors.grey.shade100, height: 1, thickness: 1),
            const SizedBox(width: 16),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.symmetric(vertical: 16),
                children: [
                  _buildDrawerItem(
                    index: 0,
                    title: "Meal Plan",
                    icon: Icons.calendar_month,
                  ),
                  _buildDrawerItem(
                    index: 1,
                    title: "Add Food",
                    icon: Icons.add_circle_outline,
                  ),
                  _buildDrawerItem(
                    index: 2,
                    title: "Recipes",
                    icon: Icons.kitchen,
                  ),
                  _buildDrawerItem(
                    index: 3,
                    title: "Analytics",
                    icon: Icons.bar_chart,
                  ),
                  _buildDrawerItem(
                    index: 4,
                    title: "AI Chef",
                    icon: Icons.smart_toy_outlined,
                    isNew: true,
                  ),
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 16),
                    child: Divider(
                      color: Colors.grey.shade100,
                      height: 1,
                      thickness: 1,
                    ),
                  ),
                  _buildDrawerItem(
                    index: 5,
                    title: "Settings",
                    icon: Icons.settings_outlined,
                  ),
                  ListTile(
                    contentPadding: const EdgeInsets.symmetric(horizontal: 32),
                    leading: Icon(
                      Icons.help_outline,
                      color: Colors.grey.shade500,
                    ),
                    title: Text(
                      "Help & Support",
                      style: TextStyle(
                        color: Colors.grey.shade700,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                    onTap: () {},
                  ),
                ],
              ),
            ),
            Divider(color: Colors.grey.shade100, height: 1, thickness: 1),
            Padding(
              padding: const EdgeInsets.all(16),
              child: InkWell(
                borderRadius: BorderRadius.circular(12),
                onTap: () => _handleLogout(context),
                child: Padding(
                  padding: const EdgeInsets.symmetric(
                    vertical: 12,
                    horizontal: 16,
                  ),
                  child: Row(
                    children: [
                      Icon(Icons.logout, color: Colors.red.shade400),
                      const SizedBox(width: 16),
                      Text(
                        "Log Out",
                        style: TextStyle(
                          color: Colors.red.shade500,
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildDrawerItem({
    required int index,
    required String title,
    required IconData icon,
    bool isNew = false,
  }) {
    final bool isSelected = _selectedIndex == index;
    const Color primaryColor = Color(0xFF27AE60);

    return InkWell(
      onTap: () {
        setState(() => _selectedIndex = index);
        Navigator.pop(context);
      },
      child: Container(
        margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
        decoration: isSelected
            ? BoxDecoration(
                color: primaryColor.withOpacity(0.12),
                borderRadius: BorderRadius.circular(12),
              )
            : null,
        child: Stack(
          children: [
            if (isSelected)
              Positioned(
                left: 0,
                top: 8,
                bottom: 8,
                child: Container(
                  width: 4,
                  decoration: const BoxDecoration(
                    color: primaryColor,
                    borderRadius: BorderRadius.only(
                      topRight: Radius.circular(4),
                      bottomRight: Radius.circular(4),
                    ),
                  ),
                ),
              ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              child: Row(
                children: [
                  Icon(
                    icon,
                    color: isSelected ? primaryColor : Colors.grey.shade500,
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Text(
                      title,
                      style: TextStyle(
                        fontSize: 15,
                        fontWeight: isSelected
                            ? FontWeight.bold
                            : FontWeight.w500,
                        color: isSelected
                            ? Colors.green.shade900
                            : Colors.grey.shade700,
                      ),
                    ),
                  ),
                  if (isNew)
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 6,
                        vertical: 2,
                      ),
                      decoration: BoxDecoration(
                        gradient: const LinearGradient(
                          colors: [Color(0xFF6EE7B7), Color(0xFF27AE60)],
                        ),
                        borderRadius: BorderRadius.circular(4),
                      ),
                      child: const Text(
                        "NEW",
                        style: TextStyle(
                          color: Colors.white,
                          fontSize: 9,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
