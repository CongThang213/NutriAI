import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:demo/services/api_service.dart'; // Đảm bảo import đúng đường dẫn
import 'chat_bubble.dart';
import 'chat_input.dart';

class ChatComponent extends StatefulWidget {
  const ChatComponent({super.key});

  @override
  State<ChatComponent> createState() => _ChatComponentState();
}

class _ChatComponentState extends State<ChatComponent> {
  final ScrollController _scrollController = ScrollController();

  // Danh sách tin nhắn động
  final List<Map<String, dynamic>> _messages = [
    {
      "text":
          "Chào bạn! Tôi là chuyên gia dinh dưỡng AI của NutriAI. Tôi có thể giúp gì cho bữa ăn hôm nay của bạn?",
      "isBot": true,
      "time": DateFormat('hh:mm a').format(DateTime.now()),
      "isTyping": false,
    },
  ];

  bool _isTyping = false; // Trạng thái AI đang suy nghĩ

  // Hàm xử lý gửi tin nhắn
  Future<void> _handleSendMessage(String text) async {
    String currentTime = DateFormat('hh:mm a').format(DateTime.now());

    // 1. Thêm tin nhắn của User vào danh sách
    setState(() {
      _messages.add({
        "text": text,
        "isBot": false,
        "time": currentTime,
        "isTyping": false,
      });
      _isTyping = true; // Bật hiệu ứng AI đang gõ
    });

    _scrollToBottom();

    // 2. Gọi API Backend
    final result = await ApiService().askNutriAI(text);

    // 3. Nhận kết quả và hiển thị
    if (mounted) {
      setState(() {
        _isTyping = false; // Tắt hiệu ứng gõ
        _messages.add({
          "text": result['success'] ? result['answer'] : result['message'],
          "isBot": true,
          "time": DateFormat('hh:mm a').format(DateTime.now()),
          "isTyping": false,
        });
      });
      _scrollToBottom();
    }
  }

  // Hàm tự động cuộn xuống cuối
  void _scrollToBottom() {
    Future.delayed(const Duration(milliseconds: 300), () {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Theme.of(context).brightness == Brightness.dark
          ? const Color(0xFF111827)
          : const Color(0xFFF3F4F6), // Màu nền đồng bộ
      appBar: AppBar(
        title: const Text(
          "Chuyên gia NutriAI",
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        centerTitle: true,
        backgroundColor: Colors.white,
        elevation: 1,
        iconTheme: const IconThemeData(color: Colors.black),
      ),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              padding: const EdgeInsets.all(16),
              itemCount:
                  _messages.length +
                  (_isTyping ? 1 : 0), // Thêm 1 ô giả nếu AI đang gõ
              itemBuilder: (context, index) {
                // Nếu đang ở vị trí cuối cùng và AI đang gõ -> Show Bubble Typing
                if (index == _messages.length && _isTyping) {
                  return ChatBubble(
                    text: "",
                    isBot: true,
                    time: DateFormat('hh:mm a').format(DateTime.now()),
                    isTyping: true,
                  );
                }

                // Render tin nhắn bình thường
                final msg = _messages[index];
                return ChatBubble(
                  text: msg['text'],
                  isBot: msg['isBot'],
                  time: msg['time'],
                  isTyping: msg['isTyping'],
                );
              },
            ),
          ),

          // Gắn Input Component vào
          ChatInput(onSend: _handleSendMessage),
        ],
      ),
    );
  }
}
