import 'package:flutter/material.dart';

class ChatInput extends StatefulWidget {
  final Function(String) onSend;

  const ChatInput({super.key, required this.onSend});

  @override
  State<ChatInput> createState() => _ChatInputState();
}

class _ChatInputState extends State<ChatInput> {
  final TextEditingController _controller = TextEditingController();

  void _handleSend() {
    final text = _controller.text.trim();
    if (text.isNotEmpty) {
      widget.onSend(text); // Bắn chữ ra ngoài cho ChatComponent xử lý
      _controller.clear(); // Xóa trắng ô nhập
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Container(
      padding: const EdgeInsets.all(16),
      color: isDark ? const Color(0xFF1F2937) : Colors.white,
      child: Column(
        children: [
          _buildSuggestions(isDark),
          const SizedBox(height: 12),
          Row(
            children: [
              const Icon(Icons.sentiment_satisfied_alt, color: Colors.grey),
              const SizedBox(width: 10),
              Expanded(
                child: TextField(
                  controller: _controller,
                  decoration: InputDecoration(
                    hintText: "Nhập câu hỏi...",
                    filled: true,
                    fillColor: isDark
                        ? const Color(0xFF111827)
                        : const Color(0xFFF3F4F6),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(25),
                      borderSide: BorderSide.none,
                    ),
                  ),
                  onSubmitted: (_) =>
                      _handleSend(), // Bấm Enter trên bàn phím cũng gửi
                ),
              ),
              const SizedBox(width: 10),
              CircleAvatar(
                backgroundColor: const Color(0xFF10B981),
                child: IconButton(
                  icon: const Icon(Icons.send, color: Colors.white, size: 18),
                  onPressed: _handleSend, // Bấm nút Send
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildSuggestions(bool isDark) {
    List<String> suggestions = [
      "Thịt bò bao nhiêu calo?",
      "Gợi ý thực đơn giảm cân",
      "Ăn gì nhiều đạm?",
    ];
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(
        children: suggestions
            .map(
              (label) => Container(
                margin: const EdgeInsets.only(right: 8),
                child: ActionChip(
                  label: Text(label, style: const TextStyle(fontSize: 12)),
                  backgroundColor: isDark
                      ? const Color(0xFF111827)
                      : const Color(0xFFF3F4F6),
                  onPressed: () {
                    _controller.text =
                        label; // Bấm vào gợi ý sẽ điền chữ vào ô nhập
                  },
                ),
              ),
            )
            .toList(),
      ),
    );
  }
}
