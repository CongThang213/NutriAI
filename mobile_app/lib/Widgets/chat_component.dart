import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:demo/services/api_service.dart';
import 'chat_bubble.dart';
import 'chat_input.dart';
import '../pages/user_memory_page.dart';

class ChatComponent extends StatefulWidget {
  const ChatComponent({super.key});

  @override
  State<ChatComponent> createState() => _ChatComponentState();
}

class _ChatComponentState extends State<ChatComponent> {
  final ScrollController _scrollController = ScrollController();
  final ApiService _apiService = ApiService();

  List<Map<String, dynamic>> _messages = [];
  List<String> _reminders = [];

  bool _isLoadingHistory = true;
  bool _isTyping = false;
  String? _sessionId; // Lưu sessionId để gửi kèm theo mỗi tin nhắn

  @override
  void initState() {
    super.initState();
    _initChat();
  }

  // Khởi tạo Chat: Tải Lịch sử và Nhắc nhở
  Future<void> _initChat() async {
    final results = await Future.wait([
      _apiService
          .getChatHistory(), // Bạn cần đảm bảo api_service.dart đã có hàm này
      _apiService
          .getChatReminders(), // Bạn cần đảm bảo api_service.dart đã có hàm này
    ]);

    final historyRes = results[0];
    final reminderRes = results[1];

    if (mounted) {
      setState(() {
        // Xử lý Lịch sử Chat
        if (historyRes['success'] == true && historyRes['data'] != null) {
          final items = historyRes['data']['items'] as List? ?? [];

          if (items.isEmpty) {
            // Nếu là user mới, hiển thị câu chào mặc định
            _messages.add({
              "text":
                  "Chào bạn! Tôi là chuyên gia dinh dưỡng AI của NutriAI. Tôi có thể giúp gì cho bữa ăn hôm nay của bạn?",
              "isBot": true,
              "time": DateFormat('hh:mm a').format(DateTime.now()),
              "isTyping": false,
            });
          } else {
            // Parse data từ backend trả về. Đảo ngược list vì backend trả mới nhất ở đầu
            for (var item in items.reversed) {
              _sessionId ??=
                  item['session_id']; // Cập nhật sessionId từ lịch sử

              // Add tin nhắn User
              _messages.add({
                "text": item['message'],
                "isBot": false,
                "time": DateFormat(
                  'hh:mm a',
                ).format(DateTime.parse(item['created_at']).toLocal()),
                "isTyping": false,
              });

              // Add câu trả lời của Bot
              _messages.add({
                "text": item['response'],
                "isBot": true,
                "time": DateFormat(
                  'hh:mm a',
                ).format(DateTime.parse(item['created_at']).toLocal()),
                "isTyping": false,
              });
            }
          }
        }

        // Xử lý Reminders
        if (reminderRes['success'] == true && reminderRes['data'] != null) {
          final fetchedReminders = reminderRes['data']['reminders'] as List?;
          if (fetchedReminders != null) {
            _reminders = List<String>.from(fetchedReminders);
          }
        }

        _isLoadingHistory = false;
      });
      _scrollToBottom();
    }
  }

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

    // 2. Gọi API Backend (Nhớ truyền sessionId)
    // Cần cập nhật hàm askNutriAI hoặc sendChatMessage trong api_service.dart để nhận sessionId
    final result = await _apiService.sendChatMessage(
      text,
      sessionId: _sessionId,
    );

    // 3. Nhận kết quả và hiển thị
    if (mounted) {
      setState(() {
        _isTyping = false; // Tắt hiệu ứng gõ

        if (result['success']) {
          final data = result['data'];
          _sessionId = data['session_id']; // Cập nhật sessionId cho lượt tới

          _messages.add({
            "text": data['answer'],
            "isBot": true,
            "time": DateFormat('hh:mm a').format(DateTime.now()),
            "isTyping": false,
          });
        } else {
          _messages.add({
            "text": result['message'] ?? "Có lỗi xảy ra, vui lòng thử lại.",
            "isBot": true,
            "time": DateFormat('hh:mm a').format(DateTime.now()),
            "isTyping": false,
          });
        }
      });
      _scrollToBottom();
    }
  }

  // Xử lý khi bấm vào các nút Hành động nhanh
  Future<void> _handleQuickAction(
    String actionType,
    dynamic value,
    String userText,
  ) async {
    String currentTime = DateFormat('hh:mm a').format(DateTime.now());

    // 1. Hiện câu nói của người dùng lên màn hình chat
    setState(() {
      _messages.add({
        "text": userText,
        "isBot": false,
        "time": currentTime,
        "isTyping": false,
      });
      _isTyping = true; // Bot bắt đầu "suy nghĩ"
    });
    _scrollToBottom();

    // 2. Gọi API tương ứng
    Map<String, dynamic> result;
    String botReply = "";

    if (actionType == 'water') {
      result = await _apiService.logWater(value as int);
      if (result['success']) {
        final data = result['data'];
        botReply =
            "Đã ghi nhận! Bạn vừa uống ${value}ml nước. \nTổng hôm nay: ${data['total_water_ml']}/${data['daily_target_ml']}ml. \nBạn còn cần bổ sung ${data['remaining_ml']}ml nữa nhé! 💧";
      } else {
        botReply = "Xin lỗi, mình chưa thể ghi nhận lượng nước lúc này.";
      }
    } else if (actionType == 'health') {
      result = await _apiService.updateHealthStatus(value as String);
      if (result['success']) {
        botReply =
            "Đã cập nhật tình trạng sức khỏe của bạn. AI Chef sẽ ưu tiên gợi ý các món ăn mềm, dễ tiêu để giúp bạn mau khỏe nhé! Hãy nghỉ ngơi nhiều hơn. 🥣";
      } else {
        botReply = "Xin lỗi, có lỗi khi cập nhật tình trạng sức khỏe.";
      }
    }

    // 3. Hiện câu trả lời của AI
    if (mounted) {
      setState(() {
        _isTyping = false;
        _messages.add({
          "text": botReply,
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
          : const Color(0xFFF3F4F6),
      appBar: AppBar(
        title: const Text(
          "Chuyên gia NutriAI",
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        centerTitle: true,
        backgroundColor: Colors.white,
        elevation: 1,
        iconTheme: const IconThemeData(color: Colors.black),
        actions: [
          // THÊM NÚT NÀY VÀO ĐÂY
          IconButton(
            icon: const Icon(Icons.psychology, color: Color(0xFF27AE60)),
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (context) => const UserMemoryPage()),
              );
            },
          ),
        ],
      ),
      body: _isLoadingHistory
          ? const Center(
              child: CircularProgressIndicator(color: Color(0xFF27AE60)),
            )
          : Column(
              children: [
                Expanded(
                  child: ListView.builder(
                    controller: _scrollController,
                    padding: const EdgeInsets.all(16),
                    itemCount:
                        _messages.length +
                        (_reminders.isNotEmpty ? 1 : 0) +
                        (_isTyping ? 1 : 0),
                    itemBuilder: (context, index) {
                      // Hiển thị Reminders ở dòng trên cùng (Index 0)
                      if (index == 0 && _reminders.isNotEmpty) {
                        return _buildRemindersList();
                      }

                      // Tính toán index chuẩn cho mảng _messages
                      final msgIndex = _reminders.isNotEmpty
                          ? index - 1
                          : index;

                      // Nếu đang ở vị trí cuối cùng và AI đang gõ -> Show Bubble Typing
                      if (msgIndex == _messages.length && _isTyping) {
                        return ChatBubble(
                          text: "",
                          isBot: true,
                          time: DateFormat('hh:mm a').format(DateTime.now()),
                          isTyping: true,
                        );
                      }

                      // Render tin nhắn bình thường
                      final msg = _messages[msgIndex];
                      return ChatBubble(
                        text: msg['text'],
                        isBot: msg['isBot'],
                        time: msg['time'],
                        isTyping: msg['isTyping'],
                      );
                    },
                  ),
                ),

                // Dải Nút Hành Động Nhanh (Quick Actions)
                Container(
                  height: 50,
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  margin: const EdgeInsets.only(bottom: 8),
                  child: ListView(
                    scrollDirection: Axis.horizontal,
                    children: [
                      _buildActionChip(
                        icon: "💧",
                        label: "+200ml Nước",
                        onTap: () => _handleQuickAction(
                          'water',
                          200,
                          "Tôi vừa uống 200ml nước",
                        ),
                      ),
                      const SizedBox(width: 8),
                      _buildActionChip(
                        icon: "🤒",
                        label: "Tôi hơi mệt",
                        onTap: () => _handleQuickAction(
                          'health',
                          'sick_light',
                          "Hôm nay tôi thấy hơi mệt mỏi trong người",
                        ),
                      ),
                      const SizedBox(width: 8),
                      _buildActionChip(
                        icon: "💪",
                        label: "Tôi đã khỏe",
                        onTap: () => _handleQuickAction(
                          'health',
                          'normal',
                          "Tôi đã khỏe lại bình thường rồi",
                        ),
                      ),
                    ],
                  ),
                ),

                ChatInput(onSend: _handleSendMessage),
              ],
            ),
    );
  }

  Widget _buildActionChip({
    required String icon,
    required String label,
    required VoidCallback onTap,
  }) {
    return ActionChip(
      avatar: Text(icon, style: const TextStyle(fontSize: 16)),
      label: Text(
        label,
        style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500),
      ),
      backgroundColor: Colors.white,
      side: BorderSide(color: Colors.grey.shade300),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
      onPressed: onTap,
    );
  }

  // Khối giao diện hiển thị các Reminders từ Backend
  Widget _buildRemindersList() {
    return Padding(
      padding: const EdgeInsets.only(bottom: 20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(
                Icons.lightbulb_outline,
                size: 16,
                color: Colors.amber.shade700,
              ),
              const SizedBox(width: 8),
              Text(
                "Gợi ý cho bạn",
                style: TextStyle(
                  fontSize: 13,
                  fontWeight: FontWeight.bold,
                  color: Colors.grey.shade700,
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          ..._reminders
              .map(
                (reminder) => Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: InkWell(
                    onTap: () {
                      // Bấm vào gợi ý sẽ gửi nội dung lên Chat Input hoặc bắn đi luôn
                      _handleSendMessage(reminder);
                    },
                    borderRadius: BorderRadius.circular(12),
                    child: Container(
                      width: double.infinity,
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: Colors.amber.shade50,
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(
                          color: Colors.amber.shade200,
                          width: 1,
                        ),
                      ),
                      child: Text(
                        reminder,
                        style: TextStyle(
                          color: Colors.amber.shade900,
                          fontSize: 13,
                        ),
                      ),
                    ),
                  ),
                ),
              )
              .toList(),
        ],
      ),
    );
  }
}
