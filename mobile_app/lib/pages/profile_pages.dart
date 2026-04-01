import 'package:flutter/material.dart';

class ProfilePages extends StatelessWidget {
  const ProfilePages({super.key});

  final Color primaryColor = const Color(0xFF10B981); // Emerald 500

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final bgColor = isDark ? const Color(0xFF111827) : const Color(0xFFF3F4F6);
    final surfaceColor = isDark ? const Color(0xFF1F2937) : Colors.white;
    final textColor = isDark ? const Color(0xFFF9FAFB) : const Color(0xFF1F2937);
    final subTextColor = isDark ? const Color(0xFF9CA3AF) : const Color(0xFF6B7280);
    final borderColor = isDark ? const Color(0xFF374151) : const Color(0xFFF3F4F6);

    return Scaffold(
      backgroundColor: bgColor,
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 24),
          children: [
            // 1. Phần Đầu (Avatar & Thông tin cơ bản)
            _buildProfileHeader(isDark, surfaceColor, textColor, subTextColor, borderColor),
            const SizedBox(height: 24),

            // 2. Thẻ Thông tin cá nhân
            _buildInfoCard(
              title: "Thông tin cá nhân",
              icon: Icons.badge_rounded,
              iconColor: Colors.blue,
              iconBgColor: isDark ? Colors.blue[900]!.withOpacity(0.3) : Colors.blue[100]!,
              surfaceColor: surfaceColor,
              textColor: textColor,
              subTextColor: subTextColor,
              borderColor: borderColor,
              items: [
                _InfoItem("Ngày sinh", "15/05/1998", valueColor: Colors.orange),
                _InfoItem("Giới tính", "Nam"),
                _InfoItem("Chiều cao", "170 cm"),
                _InfoItem("Cân nặng", "68.5 kg"),
              ],
            ),

            // 3. Thẻ Mục tiêu & Dinh dưỡng
            _buildInfoCard(
              title: "Mục tiêu & Dinh dưỡng",
              icon: Icons.track_changes_rounded,
              iconColor: Colors.purple,
              iconBgColor: isDark ? Colors.purple[900]!.withOpacity(0.3) : Colors.purple[100]!,
              surfaceColor: surfaceColor,
              textColor: textColor,
              subTextColor: subTextColor,
              borderColor: borderColor,
              actionText: "Chỉnh sửa",
              items: [
                _InfoItem("Mục tiêu", "Giảm cân", isTag: true, tagColor: Colors.green),
                _InfoItem("Cân nặng mục tiêu", "65 kg"),
                _InfoItem("Calories/ngày", "2000 kcal", valueColor: Colors.orange),
              ],
            ),

            // 4. Thẻ Sức khỏe
            _buildInfoCard(
              title: "Sức khỏe",
              icon: Icons.favorite_rounded,
              iconColor: Colors.pink,
              iconBgColor: isDark ? Colors.pink[900]!.withOpacity(0.3) : Colors.pink[100]!,
              surfaceColor: surfaceColor,
              textColor: textColor,
              subTextColor: subTextColor,
              borderColor: borderColor,
              actionText: "Cập nhật",
              items: [
                _InfoItem("Tình trạng", "Không có", valueColor: subTextColor),
                _InfoItem("Dị ứng", "Không có", valueColor: subTextColor),
                _InfoItem("Chế độ ăn", "Không", valueColor: subTextColor),
              ],
            ),

            // 5. Cài đặt
            _buildSectionTitle("Cài đặt", subTextColor),
            _buildActionGroup(
              surfaceColor: surfaceColor,
              borderColor: borderColor,
              children: [
                _buildActionRow(Icons.notifications_rounded, "Thông báo", Colors.orange, isDark, textColor, borderColor),
                _buildActionRow(Icons.language_rounded, "Ngôn ngữ", Colors.blue, isDark, textColor, borderColor),
                _buildActionRow(Icons.straighten_rounded, "Đơn vị", Colors.grey, isDark, textColor, borderColor),
                _buildActionRow(Icons.security_rounded, "Bảo mật", Colors.green, isDark, textColor, Colors.transparent), // Không có viền ở cuối
              ],
            ),

            // 6. Hỗ trợ
            _buildSectionTitle("Hỗ trợ", subTextColor),
            _buildActionGroup(
              surfaceColor: surfaceColor,
              borderColor: borderColor,
              children: [
                _buildActionRow(Icons.help_outline_rounded, "Hướng dẫn sử dụng", Colors.pink, isDark, textColor, borderColor),
                _buildActionRow(Icons.support_agent_rounded, "Liên hệ hỗ trợ", Colors.indigo, isDark, textColor, borderColor),
                _buildActionRow(Icons.star_rounded, "Đánh giá ứng dụng", Colors.yellow[700]!, isDark, textColor, borderColor),
                _buildActionRow(Icons.description_rounded, "Điều khoản dịch vụ", Colors.grey, isDark, textColor, Colors.transparent),
              ],
            ),

            // 7. Tài khoản
            _buildSectionTitle("Tài khoản", subTextColor),
            _buildActionGroup(
              surfaceColor: surfaceColor,
              borderColor: borderColor,
              children: [
                _buildActionRow(Icons.vpn_key_rounded, "Đổi mật khẩu", Colors.teal, isDark, textColor, borderColor),
                _buildActionRow(Icons.logout_rounded, "Đăng xuất", Colors.orange, isDark, textColor, borderColor, showChevron: false),
                _buildActionRow(Icons.delete_forever_rounded, "Xóa tài khoản", Colors.red, isDark, Colors.red, Colors.transparent, chevronColor: isDark ? Colors.red[800] : Colors.red[300]),
              ],
            ),

            // 8. Phiên bản
            Padding(
              padding: const EdgeInsets.only(top: 8, bottom: 40),
              child: Center(
                child: Text("Phiên bản 1.0.2", style: TextStyle(color: subTextColor.withOpacity(0.5), fontSize: 12)),
              ),
            )
          ],
        ),
      ),
    );
  }

  // --- WIDGETS CON ---

  Widget _buildProfileHeader(bool isDark, Color surfaceColor, Color textColor, Color subTextColor, Color borderColor) {
    return Column(
      children: [
        Stack(
          children: [
            Container(
              width: 100, height: 100,
              padding: const EdgeInsets.all(4),
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: const LinearGradient(colors: [Color(0xFF10B981), Colors.tealAccent], begin: Alignment.topLeft, end: Alignment.bottomRight),
                boxShadow: [BoxShadow(color: primaryColor.withOpacity(0.3), blurRadius: 10, offset: const Offset(0, 4))],
              ),
              child: CircleAvatar(
                backgroundColor: surfaceColor,
                backgroundImage: const NetworkImage("https://i.pravatar.cc/150"), // Placeholder avatar
              ),
            ),
            Positioned(
              bottom: 0, right: 0,
              child: Container(
                padding: const EdgeInsets.all(6),
                decoration: BoxDecoration(
                  color: surfaceColor,
                  shape: BoxShape.circle,
                  border: Border.all(color: borderColor),
                  boxShadow: const [BoxShadow(color: Colors.black12, blurRadius: 4)],
                ),
                child: Icon(Icons.edit_rounded, size: 16, color: primaryColor),
              ),
            )
          ],
        ),
        const SizedBox(height: 16),
        Text("Nguyễn Văn A", style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: textColor)),
        const SizedBox(height: 4),
        Text("nguyenvana@email.com", style: TextStyle(fontSize: 14, color: subTextColor)),
        const SizedBox(height: 12),
        TextButton.icon(
          onPressed: () {},
          icon: Icon(Icons.edit_note_rounded, size: 18, color: primaryColor),
          label: Text("Sửa hồ sơ", style: TextStyle(color: primaryColor, fontWeight: FontWeight.w500)),
          style: TextButton.styleFrom(
            backgroundColor: primaryColor.withOpacity(0.1),
            padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(30)),
          ),
        )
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
        boxShadow: const [BoxShadow(color: Colors.black12, blurRadius: 2, offset: Offset(0, 1))],
      ),
      child: Column(
        children: [
          Row(
            children: [
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(color: iconBgColor, borderRadius: BorderRadius.circular(10)),
                child: Icon(icon, color: iconColor, size: 20),
              ),
              const SizedBox(width: 12),
              Expanded(child: Text(title, style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: textColor))),
              if (actionText != null)
                Text(actionText, style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500, color: primaryColor)),
            ],
          ),
          Padding(
            padding: const EdgeInsets.only(top: 12, bottom: 16),
            child: Divider(color: borderColor, height: 1),
          ),
          ...items.map((item) => Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(item.label, style: TextStyle(color: subTextColor, fontSize: 14)),
                item.isTag
                    ? Container(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                        decoration: BoxDecoration(
                          color: item.tagColor!.withOpacity(0.15),
                          borderRadius: BorderRadius.circular(6),
                        ),
                        child: Text(item.value, style: TextStyle(color: item.tagColor, fontSize: 12, fontWeight: FontWeight.bold)),
                      )
                    : Text(item.value, style: TextStyle(fontWeight: FontWeight.w500, fontSize: 14, color: item.valueColor ?? textColor)),
              ],
            ),
          )).toList(),
        ],
      ),
    );
  }

  Widget _buildSectionTitle(String title, Color color) {
    return Padding(
      padding: const EdgeInsets.only(left: 4, bottom: 8, top: 8),
      child: Text(title.toUpperCase(), style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold, color: color, letterSpacing: 1)),
    );
  }

  Widget _buildActionGroup({required Color surfaceColor, required Color borderColor, required List<Widget> children}) {
    return Container(
      margin: const EdgeInsets.only(bottom: 20),
      decoration: BoxDecoration(
        color: surfaceColor,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: borderColor),
        boxShadow: const [BoxShadow(color: Colors.black12, blurRadius: 2, offset: Offset(0, 1))],
      ),
      child: Column(children: children),
    );
  }

  Widget _buildActionRow(IconData icon, String title, Color iconColor, bool isDark, Color textColor, Color borderBottomColor, {bool showChevron = true, Color? chevronColor}) {
    return Container(
      decoration: BoxDecoration(border: Border(bottom: BorderSide(color: borderBottomColor))),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: () {},
          borderRadius: BorderRadius.circular(20),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(6),
                  decoration: BoxDecoration(
                    color: isDark ? iconColor.withOpacity(0.2) : iconColor.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Icon(icon, color: iconColor, size: 18),
                ),
                const SizedBox(width: 12),
                Expanded(child: Text(title, style: TextStyle(fontSize: 14, fontWeight: FontWeight.w500, color: textColor))),
                if (showChevron) Icon(Icons.chevron_right_rounded, color: chevronColor ?? Colors.grey[400], size: 20),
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

  _InfoItem(this.label, this.value, {this.valueColor, this.isTag = false, this.tagColor});
}