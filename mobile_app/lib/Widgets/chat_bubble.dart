import 'package:flutter/material.dart';

class ChatBubble extends StatelessWidget {
  final String text;
  final bool isBot;
  final String time;
  final bool isTyping;

  const ChatBubble({
    required this.text,
    required this.isBot,
    required this.time,
    this.isTyping = false,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.end,
        mainAxisAlignment: isBot ? MainAxisAlignment.start : MainAxisAlignment.end,
        children: [
          if (isBot) _buildAvatar(isDark),
          SizedBox(width: 8),
          Flexible(
            child: Column(
              crossAxisAlignment: isBot ? CrossAxisAlignment.start : CrossAxisAlignment.end,
              children: [
                Container(
                  padding: EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: isBot 
                        ? (isDark ? Color(0xFF1F2937) : Colors.white)
                        : Color(0xFF10B981),
                    borderRadius: BorderRadius.only(
                      topLeft: Radius.circular(isBot ? 0 : 20),
                      topRight: Radius.circular(isBot ? 20 : 0),
                      bottomLeft: Radius.circular(20),
                      bottomRight: Radius.circular(20),
                    ),
                    boxShadow: [BoxShadow(color: Colors.black12, blurRadius: 4)],
                  ),
                  child: isTyping ? _TypingIndicator() : Text(
                    text,
                    style: TextStyle(
                      color: isBot ? (isDark ? Colors.white : Colors.black) : Colors.white,
                    ),
                  ),
                ),
                SizedBox(height: 4),
                Text(time, style: TextStyle(fontSize: 10, color: Colors.grey)),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildAvatar(bool isDark) {
    return CircleAvatar(
      radius: 16,
      backgroundColor: isDark ? Color(0xFF1E3A8A) : Color(0xFFDBEAFE),
      child: Text("👋", style: TextStyle(fontSize: 16)),
    );
  }
}

// Hiệu ứng 3 dấu chấm nhảy
class _TypingIndicator extends StatefulWidget {
  @override
  _TypingIndicatorState createState() => _TypingIndicatorState();
}

class _TypingIndicatorState extends State<_TypingIndicator> with TickerProviderStateMixin {
  late List<AnimationController> _controllers;

  @override
  void initState() {
    super.initState();
    _controllers = List.generate(3, (i) => AnimationController(
      vsync: this, duration: Duration(milliseconds: 600))..repeat(reverse: true));
  }

  @override
  void dispose() {
    for (var c in _controllers) c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: List.generate(3, (i) => AnimatedBuilder(
        animation: _controllers[i],
        builder: (context, child) => Container(
          margin: EdgeInsets.symmetric(horizontal: 2),
          height: 6, width: 6,
          decoration: BoxDecoration(
            color: Colors.grey.withOpacity(0.5 + (_controllers[i].value * 0.5)),
            shape: BoxShape.circle,
          ),
        ),
      )),
    );
  }
}