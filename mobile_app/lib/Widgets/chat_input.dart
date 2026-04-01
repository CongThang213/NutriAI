import 'package:flutter/material.dart';

class ChatInput extends StatelessWidget {
  final Function(String) onSend;

  ChatInput({required this.onSend});

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    
    return Container(
      padding: EdgeInsets.all(16),
      color: isDark ? Color(0xFF1F2937) : Colors.white,
      child: Column(
        children: [
          _buildSuggestions(isDark),
          SizedBox(height: 12),
          Row(
            children: [
              Icon(Icons.sentiment_satisfied_alt, color: Colors.grey),
              SizedBox(width: 10),
              Expanded(
                child: TextField(
                  decoration: InputDecoration(
                    hintText: "Nhập câu hỏi...",
                    filled: true,
                    fillColor: isDark ? Color(0xFF111827) : Color(0xFFF3F4F6),
                    border: OutlineInputBorder(borderRadius: BorderRadius.circular(25), borderSide: BorderSide.none),
                  ),
                ),
              ),
              SizedBox(width: 10),
              CircleAvatar(
                backgroundColor: Color(0xFF10B981),
                child: IconButton(icon: Icon(Icons.send, color: Colors.white, size: 18), onPressed: () {}),
              )
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildSuggestions(bool isDark) {
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(
        children: ["🥓 Thêm đạm", "🥦 Rau xanh", "💧 Uống nước"].map((label) => 
          Container(
            margin: EdgeInsets.only(right: 8),
            child: ActionChip(
              label: Text(label, style: TextStyle(fontSize: 12)),
              backgroundColor: isDark ? Color(0xFF111827) : Color(0xFFF3F4F6),
              onPressed: () {},
            ),
          )
        ).toList(),
      ),
    );
  }
}