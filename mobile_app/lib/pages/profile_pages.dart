import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart';
import 'package:demo/services/api_service.dart';
import 'package:intl/intl.dart';

class ProfilePages extends StatefulWidget {
  const ProfilePages({super.key});

  @override
  State<ProfilePages> createState() => _ProfilePagesState();
}

class _ProfilePagesState extends State<ProfilePages> {
  final Color primaryColor = const Color(0xFF10B981); // Emerald 500

  bool _isLoading = true;
  Map<String, dynamic> _userInfo = {};
  Map<String, dynamic> _userProfile = {};
  Map<String, dynamic> _userGoal = {};

  @override
  void initState() {
    super.initState();
    _loadAllData();
  }

  Future<void> _loadAllData() async {
    final api = ApiService();

    // Gọi song song 3 API để tiết kiệm thời gian
    final results = await Future.wait([
      api.getUserInfo(),
      api.getUserProfile(),
      api.getActiveGoal(),
    ]);

    // Debug log
    debugPrint("=== PROFILE PAGE DATA LOADED ===");
    debugPrint("Result[0] (UserInfo): ${results[0]}");
    debugPrint("Result[1] (UserProfile): ${results[1]}");
    debugPrint("Result[2] (ActiveGoal): ${results[2]}");

    if (mounted) {
      setState(() {
        if (results[0]?['success'] == true) {
          _userInfo = results[0]?['data'] ?? {};
          debugPrint("UserInfo set: $_userInfo");
        }
        if (results[1]?['success'] == true) {
          _userProfile = results[1]?['data'] ?? {};
          debugPrint("UserProfile set: $_userProfile");
        }
        if (results[2] != null) {
          _userGoal = results[2]!;
          debugPrint("UserGoal set: $_userGoal");
        }
        _isLoading = false;
      });
    }
  }

  // Helper format ngày sinh
  String _formatDate(String? dateStr) {
    if (dateStr == null || dateStr.isEmpty) return "Chưa cập nhật";
    try {
      final DateTime date = DateTime.parse(dateStr);
      return DateFormat('dd/MM/yyyy').format(date);
    } catch (e) {
      return dateStr;
    }
  }

  // Helper dịch Giới tính
  String _translateGender(String? gender) {
    if (gender == 'male') return "Nam";
    if (gender == 'female') return "Nữ";
    if (gender == 'other') return "Khác";
    return "Chưa cập nhật";
  }

  // Helper dịch Mục tiêu
  String _translateGoal(String? goal) {
    if (goal == 'weight_loss') return "Giảm cân";
    if (goal == 'weight_gain') return "Tăng cân";
    if (goal == 'maintain') return "Duy trì";
    if (goal == 'healthy_lifestyle') return "Sống khỏe";
    return "Chưa thiết lập";
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final bgColor = isDark ? const Color(0xFF111827) : const Color(0xFFF3F4F6);
    final surfaceColor = isDark ? const Color(0xFF1F2937) : Colors.white;
    final textColor = isDark
        ? const Color(0xFFF9FAFB)
        : const Color(0xFF1F2937);
    final subTextColor = isDark
        ? const Color(0xFF9CA3AF)
        : const Color(0xFF6B7280);
    final borderColor = isDark
        ? const Color(0xFF374151)
        : const Color(0xFFF3F4F6);

    if (_isLoading) {
      return Scaffold(
        backgroundColor: bgColor,
        body: const Center(
          child: CircularProgressIndicator(color: Color(0xFF10B981)),
        ),
      );
    }

    return Scaffold(
      backgroundColor: bgColor,
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 24),
          children: [
            // 1. Phần Đầu (Avatar & Thông tin cơ bản)
            _buildProfileHeader(
              isDark,
              surfaceColor,
              textColor,
              subTextColor,
              borderColor,
            ),
            const SizedBox(height: 24),

            // 2. Thẻ Thông tin cá nhân
            _buildInfoCard(
              title: "Thông tin cá nhân",
              icon: Icons.badge_rounded,
              iconColor: Colors.blue,
              iconBgColor: isDark
                  ? Colors.blue[900]!.withOpacity(0.3)
                  : Colors.blue[100]!,
              surfaceColor: surfaceColor,
              textColor: textColor,
              subTextColor: subTextColor,
              borderColor: borderColor,
              items: [
                _InfoItem(
                  "Ngày sinh",
                  _formatDate(_userProfile['date_of_birth']),
                ),
                _InfoItem(
                  "Tuổi",
                  "${_userProfile['age'] ?? '--'} tuổi",
                  valueColor: Colors.orange,
                ),
                _InfoItem(
                  "Giới tính",
                  _translateGender(_userProfile['gender']),
                ),
                _InfoItem(
                  "Chiều cao",
                  "${_userProfile['height_cm'] ?? '--'} cm",
                ),
                _InfoItem(
                  "Cân nặng",
                  "${_userGoal['current_weight_kg'] ?? '--'} kg",
                ),
              ],
            ),

            // 3. Thẻ Mục tiêu & Dinh dưỡng
            _buildInfoCard(
              title: "Mục tiêu & Dinh dưỡng",
              icon: Icons.track_changes_rounded,
              iconColor: Colors.purple,
              iconBgColor: isDark
                  ? Colors.purple[900]!.withOpacity(0.3)
                  : Colors.purple[100]!,
              surfaceColor: surfaceColor,
              textColor: textColor,
              subTextColor: subTextColor,
              borderColor: borderColor,
              actionText: "Chỉnh sửa",
              items: [
                _InfoItem(
                  "Mục tiêu",
                  _translateGoal(_userGoal['goal_type']),
                  isTag: true,
                  tagColor: Colors.green,
                ),
                _InfoItem(
                  "Cân nặng đích",
                  "${_userGoal['target_weight_kg'] ?? '--'} kg",
                ),
                _InfoItem(
                  "Calories/ngày",
                  "${_userGoal['daily_calorie_target'] ?? '--'} kcal",
                  valueColor: Colors.orange,
                ),
                _InfoItem(
                  "BMI",
                  "${_userProfile['bmi'] ?? '--'} (${_userProfile['bmi_category'] ?? ''})",
                ),
              ],
            ),

            // Các phần Cài đặt, Hỗ trợ, Tài khoản giữ nguyên của bạn...
            _buildSectionTitle("Cài đặt", subTextColor),
            _buildActionGroup(
              surfaceColor: surfaceColor,
              borderColor: borderColor,
              children: [
                _buildActionRow(
                  Icons.notifications_rounded,
                  "Thông báo",
                  Colors.orange,
                  isDark,
                  textColor,
                  borderColor,
                ),
                _buildActionRow(
                  Icons.language_rounded,
                  "Ngôn ngữ",
                  Colors.blue,
                  isDark,
                  textColor,
                  borderColor,
                ),
              ],
            ),

            _buildSectionTitle("Tài khoản", subTextColor),
            _buildActionGroup(
              surfaceColor: surfaceColor,
              borderColor: borderColor,
              children: [
                _buildActionRow(
                  Icons.vpn_key_rounded,
                  "Đổi mật khẩu",
                  Colors.teal,
                  isDark,
                  textColor,
                  borderColor,
                ),
                _buildActionRow(
                  Icons.logout_rounded,
                  "Đăng xuất",
                  Colors.orange,
                  isDark,
                  textColor,
                  borderColor,
                  showChevron: false,
                  onTap: () async {
                    await ApiService().logout();
                    if (context.mounted)
                      Navigator.pushReplacementNamed(context, '/login');
                  },
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }

  // --- WIDGETS CON ---

  Widget _buildProfileHeader(
    bool isDark,
    Color surfaceColor,
    Color textColor,
    Color subTextColor,
    Color borderColor,
  ) {
    String fullName = _userInfo['full_name'] ?? "Người dùng NutriAI";
    String email = _userInfo['email'] ?? "Chưa cập nhật email";
    String? avatarUrl = _userProfile['profile_image_url'];

    return Column(
      children: [
        Stack(
          children: [
            Container(
              width: 100,
              height: 100,
              padding: const EdgeInsets.all(4),
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: const LinearGradient(
                  colors: [Color(0xFF10B981), Colors.tealAccent],
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),
                boxShadow: [
                  BoxShadow(
                    color: primaryColor.withOpacity(0.3),
                    blurRadius: 10,
                    offset: const Offset(0, 4),
                  ),
                ],
              ),
              child: CircleAvatar(
                backgroundColor: surfaceColor,
                backgroundImage: avatarUrl != null
                    ? NetworkImage(avatarUrl)
                    : null,
                child: avatarUrl == null
                    ? Icon(Icons.person, size: 40, color: subTextColor)
                    : null,
              ),
            ),
            Positioned(
              bottom: 0,
              right: 0,
              child: Container(
                padding: const EdgeInsets.all(6),
                decoration: BoxDecoration(
                  color: surfaceColor,
                  shape: BoxShape.circle,
                  border: Border.all(color: borderColor),
                  boxShadow: const [
                    BoxShadow(color: Colors.black12, blurRadius: 4),
                  ],
                ),
                child: Icon(Icons.edit_rounded, size: 16, color: primaryColor),
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        Text(
          fullName,
          style: TextStyle(
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: textColor,
          ),
        ),
        const SizedBox(height: 4),
        Text(email, style: TextStyle(fontSize: 14, color: subTextColor)),
      ],
    );
  }

  Widget _buildInfoCard({
    required String title,
    required IconData icon,
    required Color iconColor,
    required Color iconBgColor,
    required Color surfaceColor,
    required Color textColor,
    required Color subTextColor,
    required Color borderColor,
    String? actionText,
    required List<_InfoItem> items,
  }) {
    return Container(
      margin: const EdgeInsets.only(bottom: 20),
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: surfaceColor,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: borderColor),
        boxShadow: const [
          BoxShadow(color: Colors.black12, blurRadius: 2, offset: Offset(0, 1)),
        ],
      ),
      child: Column(
        children: [
          Row(
            children: [
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: iconBgColor,
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Icon(icon, color: iconColor, size: 20),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(
                  title,
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.bold,
                    color: textColor,
                  ),
                ),
              ),
              if (actionText != null)
                Text(
                  actionText,
                  style: TextStyle(
                    fontSize: 13,
                    fontWeight: FontWeight.w500,
                    color: primaryColor,
                  ),
                ),
            ],
          ),
          Padding(
            padding: const EdgeInsets.only(top: 12, bottom: 16),
            child: Divider(color: borderColor, height: 1),
          ),
          ...items
              .map(
                (item) => Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        item.label,
                        style: TextStyle(color: subTextColor, fontSize: 14),
                      ),
                      item.isTag
                          ? Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 8,
                                vertical: 2,
                              ),
                              decoration: BoxDecoration(
                                color: item.tagColor!.withOpacity(0.15),
                                borderRadius: BorderRadius.circular(6),
                              ),
                              child: Text(
                                item.value,
                                style: TextStyle(
                                  color: item.tagColor,
                                  fontSize: 12,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            )
                          : Text(
                              item.value,
                              style: TextStyle(
                                fontWeight: FontWeight.w500,
                                fontSize: 14,
                                color: item.valueColor ?? textColor,
                              ),
                            ),
                    ],
                  ),
                ),
              )
              .toList(),
        ],
      ),
    );
  }

  Widget _buildSectionTitle(String title, Color color) {
    return Padding(
      padding: const EdgeInsets.only(left: 4, bottom: 8, top: 8),
      child: Text(
        title.toUpperCase(),
        style: TextStyle(
          fontSize: 12,
          fontWeight: FontWeight.bold,
          color: color,
          letterSpacing: 1,
        ),
      ),
    );
  }

  Widget _buildActionGroup({
    required Color surfaceColor,
    required Color borderColor,
    required List<Widget> children,
  }) {
    return Container(
      margin: const EdgeInsets.only(bottom: 20),
      decoration: BoxDecoration(
        color: surfaceColor,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: borderColor),
        boxShadow: const [
          BoxShadow(color: Colors.black12, blurRadius: 2, offset: Offset(0, 1)),
        ],
      ),
      child: Column(children: children),
    );
  }

  Widget _buildActionRow(
    IconData icon,
    String title,
    Color iconColor,
    bool isDark,
    Color textColor,
    Color borderBottomColor, {
    bool showChevron = true,
    Color? chevronColor,
    VoidCallback? onTap,
  }) {
    return Container(
      decoration: BoxDecoration(
        border: Border(bottom: BorderSide(color: borderBottomColor)),
      ),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: onTap ?? () {},
          // ... phần giao diện bên trong giữ nguyên của bạn
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Icon(icon, color: iconColor, size: 18),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(title, style: TextStyle(color: textColor)),
                ),
                if (showChevron)
                  const Icon(Icons.chevron_right, color: Colors.grey),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

// Class hỗ trợ để truyền dữ liệu cho các dòng thông tin
class _InfoItem {
  final String label;
  final String value;
  final Color? valueColor;
  final bool isTag;
  final Color? tagColor;

  _InfoItem(
    this.label,
    this.value, {
    this.valueColor,
    this.isTag = false,
    this.tagColor,
  });
}
