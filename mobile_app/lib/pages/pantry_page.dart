import 'package:flutter/material.dart';

class PantryPage extends StatelessWidget {
  const PantryPage({super.key});

  final Color primaryColor = const Color(0xFFF97316);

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

    return Scaffold(
      backgroundColor: bgColor,
      appBar: AppBar(
        backgroundColor: bgColor,
        elevation: 0,
        automaticallyImplyLeading: false,
        title: Text(
          "Tủ lạnh của tôi",
          style: TextStyle(
            color: textColor,
            fontSize: 24,
            fontWeight: FontWeight.bold,
            letterSpacing: -0.5,
          ),
        ),
        actions: [
          Padding(
            padding: const EdgeInsets.only(right: 16.0),
            child: InkWell(
              onTap: () {},
              borderRadius: BorderRadius.circular(50),
              child: Container(
                width: 40,
                height: 40,
                decoration: BoxDecoration(
                  color: surfaceColor,
                  shape: BoxShape.circle,
                  border: Border.all(
                    color: isDark ? Colors.grey[800]! : Colors.grey[200]!,
                  ),
                ),
                child: Icon(Icons.add, color: primaryColor),
              ),
            ),
          ),
        ],
      ),
      body: Stack(
        children: [
          // Nội dung cuộn chính
          ListView(
            padding: const EdgeInsets.fromLTRB(
              20,
              10,
              20,
              120,
            ), // Padding bottom lớn để không bị nút che
            children: [
              _buildSearchBar(isDark, surfaceColor, textColor, subTextColor),
              const SizedBox(height: 24),

              // Nhóm: Rau củ
              _buildCategoryHeader("Rau củ", "🥬", "2", isDark, textColor),
              _buildFoodItem(
                title: "Cà chua",
                subtitle: "500g",
                emoji: "🍅",
                emojiBgColor: isDark
                    ? Colors.green[900]!.withOpacity(0.3)
                    : Colors.green[100]!,
                surfaceColor: surfaceColor,
                textColor: textColor,
                subTextColor: subTextColor,
                isDark: isDark,
                expiryDate: "25/12/2024",
              ),
              _buildFoodItem(
                title: "Bông cải xanh",
                subtitle: "300g",
                emoji: "🥦",
                emojiBgColor: isDark
                    ? Colors.green[900]!.withOpacity(0.3)
                    : Colors.green[100]!,
                surfaceColor: surfaceColor,
                textColor: textColor,
                subTextColor: subTextColor,
                isDark: isDark,
              ),

              const SizedBox(height: 24),

              // Nhóm: Thịt
              _buildCategoryHeader("Thịt", "🥩", "1", isDark, textColor),
              _buildFoodItem(
                title: "Thịt gà",
                subtitle: "1kg",
                emoji: "🍗",
                emojiBgColor: isDark
                    ? Colors.red[900]!.withOpacity(0.3)
                    : Colors.red[100]!,
                surfaceColor: surfaceColor,
                textColor: textColor,
                subTextColor: subTextColor,
                isDark: isDark,
                expiryDate: "20/12/2024",
                isWarning: true,
              ),

              const SizedBox(height: 24),

              // Nhóm: Gia vị
              _buildCategoryHeader("Gia vị", "🧂", "", isDark, textColor),
              _buildFoodItem(
                title: "Nước mắm",
                subtitle: "500ml",
                emoji: "🐟",
                emojiBgColor: isDark
                    ? Colors.amber[900]!.withOpacity(0.3)
                    : Colors.amber[100]!,
                surfaceColor: surfaceColor,
                textColor: textColor,
                subTextColor: subTextColor,
                isDark: isDark,
              ),
              _buildFoodItem(
                title: "Dầu ăn",
                subtitle: "1L",
                emoji: "🌻",
                emojiBgColor: isDark
                    ? Colors.amber[900]!.withOpacity(0.3)
                    : Colors.amber[100]!,
                surfaceColor: surfaceColor,
                textColor: textColor,
                subTextColor: subTextColor,
                isDark: isDark,
              ),
            ],
          ),

          // Nút bấm dưới cùng & Hiệu ứng mờ dần (Gradient fade)
          Positioned(
            bottom: 0,
            left: 0,
            right: 0,
            child: Container(
              padding: const EdgeInsets.all(24),
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [bgColor.withOpacity(0.0), bgColor, bgColor],
                  stops: const [0.0, 0.4, 1.0],
                ),
              ),
              child: ElevatedButton(
                onPressed: () {},
                style: ElevatedButton.styleFrom(
                  backgroundColor: primaryColor,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(16),
                  ),
                  elevation: 8,
                  shadowColor: primaryColor.withOpacity(0.5),
                ),
                child: const Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.soup_kitchen, size: 24),
                    SizedBox(width: 8),
                    Text(
                      "Tôi có thể nấu gì?",
                      style: TextStyle(
                        fontSize: 18,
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
    );
  }

  // Widget: Thanh tìm kiếm
  Widget _buildSearchBar(
    bool isDark,
    Color surfaceColor,
    Color textColor,
    Color subTextColor,
  ) {
    return Container(
      decoration: BoxDecoration(
        color: surfaceColor,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 10,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: TextField(
        style: TextStyle(color: textColor),
        decoration: InputDecoration(
          hintText: "Tìm nguyên liệu...",
          hintStyle: TextStyle(color: subTextColor),
          prefixIcon: Icon(Icons.search, color: subTextColor),
          border: InputBorder.none,
          contentPadding: const EdgeInsets.symmetric(
            horizontal: 16,
            vertical: 16,
          ),
        ),
      ),
    );
  }

  // Widget: Tiêu đề danh mục
  Widget _buildCategoryHeader(
    String title,
    String emoji,
    String count,
    bool isDark,
    Color textColor,
  ) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        children: [
          Text(emoji, style: const TextStyle(fontSize: 20)),
          const SizedBox(width: 8),
          Text(
            title,
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              color: textColor,
            ),
          ),
          if (count.isNotEmpty) ...[
            const SizedBox(width: 8),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
              decoration: BoxDecoration(
                color: isDark ? Colors.grey[700] : Colors.grey[200],
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(
                count,
                style: TextStyle(
                  fontSize: 12,
                  fontWeight: FontWeight.bold,
                  color: isDark ? Colors.grey[300] : Colors.grey[600],
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }

  // Widget: Thẻ hiển thị món ăn
  Widget _buildFoodItem({
    required String title,
    required String subtitle,
    required String emoji,
    required Color emojiBgColor,
    required Color surfaceColor,
    required Color textColor,
    required Color subTextColor,
    required bool isDark,
    String? expiryDate,
    bool isWarning = false,
  }) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: surfaceColor,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(
          color: isWarning
              ? (isDark ? Colors.orange[800]! : Colors.orange[100]!)
              : (isDark ? Colors.grey[800]! : Colors.grey[100]!),
        ),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.02),
            blurRadius: 5,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Row(
        children: [
          Container(
            width: 48,
            height: 48,
            decoration: BoxDecoration(
              color: emojiBgColor,
              borderRadius: BorderRadius.circular(12),
            ),
            alignment: Alignment.center,
            child: Text(emoji, style: const TextStyle(fontSize: 24)),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: TextStyle(
                    fontWeight: FontWeight.w600,
                    fontSize: 16,
                    color: textColor,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  subtitle,
                  style: TextStyle(color: subTextColor, fontSize: 14),
                ),
              ],
            ),
          ),
          if (expiryDate != null)
            Column(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                if (isWarning)
                  Row(
                    children: [
                      Icon(
                        Icons.warning_amber_rounded,
                        size: 14,
                        color: isDark ? Colors.orange[400] : Colors.orange[500],
                      ),
                      const SizedBox(width: 4),
                      Text(
                        "Sắp hết hạn",
                        style: TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.bold,
                          color: isDark
                              ? Colors.orange[400]
                              : Colors.orange[500],
                        ),
                      ),
                    ],
                  )
                else
                  Text(
                    "Hết hạn",
                    style: TextStyle(fontSize: 12, color: subTextColor),
                  ),
                const SizedBox(height: 2),
                Text(
                  expiryDate,
                  style: TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.w500,
                    color: isWarning
                        ? (isDark ? Colors.orange[300] : Colors.orange[600])
                        : textColor,
                  ),
                ),
              ],
            ),
        ],
      ),
    );
  }
}
