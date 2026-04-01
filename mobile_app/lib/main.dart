import 'package:flutter/material.dart';
import 'pages/welcome_page.dart';
import 'pages/login_page.dart'; 

void main() {
  runApp(const NutriAIApp());
}

class NutriAIApp extends StatelessWidget {
  const NutriAIApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorSchemeSeed: Colors.green,
        scaffoldBackgroundColor: const Color(0xFFF6F7FB),
      ),
      // 1. Định nghĩa trang bắt đầu
      initialRoute: '/', 
      
      // 2. Khai báo bảng Routes tại đây
      routes: {
        '/': (context) => const WelcomePage(),
        '/login': (context) => const LoginPage(),

      },
    );
  }
}