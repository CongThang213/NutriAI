import 'package:flutter/material.dart';
import 'package:percent_indicator/circular_percent_indicator.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'login_page.dart';
import 'analytics_pages.dart';
import 'addFoods_pages.dart';
import 'pantry_page.dart';
import 'package:demo/widgets/chat_component.dart';
import 'profile_pages.dart';

class MealPlanPages extends StatefulWidget {
  const MealPlanPages({super.key});

  @override
  State<MealPlanPages> createState() => _MealPlanPagesState();
}

class _MealPlanPagesState extends State<MealPlanPages> {
  int _selectedIndex = 0;

  // ==========================================
  // 1. MOCK DATA (DỮ LIỆU GIẢ ĐỂ TEST UI)
  // ==========================================
  final int _targetCalories = 2000;

  // Macros Target
  final double _targetProtein = 120;
  final double _targetCarbs = 250;
  final double _targetFat = 65;

  // Dữ liệu món ăn các bữa
  final List<Map<String, dynamic>> _breakfastItems = [
    {"name": "Phở bò", "amount": "1 tô", "cal": 450},
    {"name": "Cà phê đen không đường", "amount": "1 ly", "cal": 15},
  ];

  final List<Map<String, dynamic>> _lunchItems = [
    {"name": "Cơm gạo lứt ức gà", "amount": "1 phần", "cal": 520},
    {"name": "Canh rau ngót", "amount": "1 bát", "cal": 45},
  ];

  final List<Map<String, dynamic>> _dinnerItems =
      []; // Cố tình để trống để test UI

  final List<Map<String, dynamic>> _snackItems = [
    {"name": "Táo", "amount": "1 quả", "cal": 95},
  ];

  // Hàm tính tổng Calo từ List
  int _calculateTotal(List<Map<String, dynamic>> items) {
    return items.fold(0, (sum, item) => sum + (item['cal'] as int));
  }

  // ==========================================
  // 2. CÁC HÀM XỬ LÝ (LOGIC)
  // ==========================================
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
    const PantryPage(),
    const AnalyticsPages(),
    const Center(child: Text("Màn hình AI", style: TextStyle(fontSize: 20))),
    const ProfilePages(),
  ];

  // ==========================================
  // 3. XÂY DỰNG GIAO DIỆN CHÍNH
  // ==========================================
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      drawer: _buildDrawer(context), // (Giữ nguyên code Drawer cũ của bạn)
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
        actions: const [
          Icon(Icons.search, color: Colors.grey),
          SizedBox(width: 15),
          Icon(Icons.notifications_none, color: Colors.grey),
          SizedBox(width: 15),
        ],
      ),
      body: _pages[_selectedIndex],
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

          // Render các Meal Card với Mock Data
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
          const SizedBox(height: 100), // Khoảng trống cho FAB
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
          onPressed: () {}, // Nút lùi ngày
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
          onPressed: () {}, // Nút tiến ngày
        ),
      ],
    );
  }

  Widget _buildCalorieCard() {
    // Tự động tính tổng calo đã ăn từ Mock Data
    int consumedCalories =
        _calculateTotal(_breakfastItems) +
        _calculateTotal(_lunchItems) +
        _calculateTotal(_dinnerItems) +
        _calculateTotal(_snackItems);

    int remaining = _targetCalories - consumedCalories;
    double percent = consumedCalories / _targetCalories;
    if (percent > 1.0) percent = 1.0;

    // Giả lập Macros đã nạp
    double consumedProtein = 65;
    double consumedCarbs = 120;
    double consumedFat = 30;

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
            animation: true, // Thêm hiệu ứng animation cho mượt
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
                consumedProtein,
                _targetProtein,
                Colors.blue,
              ),
              _buildMacroItem(
                "Carbs",
                consumedCarbs,
                _targetCarbs,
                Colors.orange,
              ),
              _buildMacroItem("Fat", consumedFat, _targetFat, Colors.red),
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
    double progress = current / total;
    if (progress > 1.0) progress = 1.0;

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

          // Danh sách món ăn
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

          // Nút Thêm Món
          InkWell(
            onTap: () {
              // TODO: Chuyển hướng sang màn hình AddFoodSearchPage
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

  // (Các hàm _buildStatTile, _buildSmallStatTile, _buildDrawer bạn giữ nguyên như code trước nhé)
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

  // Bạn copy lại hàm _buildDrawer() từ block code trước dán vào đây để đủ file nhé.
  // ==========================================
  // 5. GIAO DIỆN SIDEBAR (DRAWER)
  // ==========================================
  Widget _buildDrawer(BuildContext context) {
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
            // --- HEADER: Profile & Nút Đóng ---
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 16, 16, 24),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Avatar & PRO Badge
                  Stack(
                    clipBehavior: Clip.none,
                    children: [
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
                            )
                          ],
                          image: const DecorationImage(
                            image: NetworkImage('https://i.pravatar.cc/150?img=11'), // Ảnh mẫu
                            fit: BoxFit.cover,
                          ),
                        ),
                      ),
                      Positioned(
                        bottom: -4,
                        right: -4,
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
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
                  // Thông tin User
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const SizedBox(height: 4),
                        const Text(
                          "Alex Doe",
                          style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: Colors.black87,
                          ),
                        ),
                        InkWell(
                          onTap: () {
                            setState(() => _selectedIndex = 5); // Chuyển sang Profile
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
                  // Nút Đóng Sidebar
                  IconButton(
                    icon: const Icon(Icons.close, color: Colors.grey),
                    onPressed: () => Navigator.pop(context),
                  ),
                ],
              ),
            ),
            
            Divider(color: Colors.grey.shade100, height: 1, thickness: 1),

            // --- DANH SÁCH MENU ---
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
                    title: "Pantry",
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
                    isNew: true, // Hiển thị badge NEW
                  ),
                  
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 16),
                    child: Divider(color: Colors.grey.shade100, height: 1, thickness: 1),
                  ),
                  
                  // Secondary Nav
                  _buildDrawerItem(
                    index: 5,
                    title: "Settings",
                    icon: Icons.settings_outlined,
                  ),
                  ListTile(
                    contentPadding: const EdgeInsets.symmetric(horizontal: 32),
                    leading: Icon(Icons.help_outline, color: Colors.grey.shade500),
                    title: Text(
                      "Help & Support",
                      style: TextStyle(color: Colors.grey.shade700, fontWeight: FontWeight.w500),
                    ),
                    onTap: () {}, // Tính năng chưa code
                  ),
                ],
              ),
            ),

            // --- NÚT ĐĂNG XUẤT ---
            Divider(color: Colors.grey.shade100, height: 1, thickness: 1),
            Padding(
              padding: const EdgeInsets.all(16),
              child: InkWell(
                borderRadius: BorderRadius.circular(12),
                onTap: () => _handleLogout(context),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 16),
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

  // Hàm hỗ trợ build các mục Menu trong Sidebar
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
        setState(() => _selectedIndex = index); // Đổi màn hình
        Navigator.pop(context); // Đóng Sidebar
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
            // Thanh gạch dọc bên trái khi được chọn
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
                        fontWeight: isSelected ? FontWeight.bold : FontWeight.w500,
                        color: isSelected ? Colors.green.shade900 : Colors.grey.shade700,
                      ),
                    ),
                  ),
                  // Tag "NEW" gradient cho tính năng mới
                  if (isNew)
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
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
