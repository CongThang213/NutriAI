import 'package:demo/pages/DashBoard_pages.dart';
import 'package:flutter/material.dart';
import 'pages/welcome_page.dart';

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
      home: const DashboardPages(), 
    );
  }
}
