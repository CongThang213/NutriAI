import 'package:flutter/material.dart';
import 'chat_bubble.dart';
import 'chat_input.dart';

class ChatComponent extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text("Tư vấn AI"), centerTitle: true),
      body: Column(
        children: [
          Expanded(
            child: ListView(
              padding: EdgeInsets.all(16),
              children: [
                ChatBubble(text: "Xin chào!", isBot: true, time: "10:00 AM"),
                ChatBubble(text: "Tôi muốn thêm đạm", isBot: false, time: "10:01 AM"),
                ChatBubble(text: "", isBot: true, time: "", isTyping: true),
              ],
            ),
          ),
          ChatInput(onSend: (text) {}),
        ],
      ),
    );
  }
}