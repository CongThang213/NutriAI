import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'pages/welcome_page.dart';
import 'pages/login_page.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  final prefs = await SharedPreferences.getInstance();
  bool isFirstLaunch = prefs.getBool('isFirstLaunch') ?? true;

  runApp(NutriAIApp(isFirstLaunch: isFirstLaunch));
}

class NutriAIApp extends StatefulWidget {
  final bool isFirstLaunch;

  const NutriAIApp({super.key, required this.isFirstLaunch});

  @override
  State<NutriAIApp> createState() => _NutriAIAppState();
}

class _NutriAIAppState extends State<NutriAIApp> {
  ThemeMode _themeMode = ThemeMode.light;

  void toggleTheme() {
    setState(() {
      _themeMode = _themeMode == ThemeMode.light
          ? ThemeMode.dark
          : ThemeMode.light;
    });
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,

      // ⭐ DARK MODE CONTROL
      themeMode: _themeMode,

      theme: ThemeData(
        brightness: Brightness.light,
        useMaterial3: true,
        colorSchemeSeed: Colors.green,
        scaffoldBackgroundColor: const Color(0xFFF6F7FB),
      ),

      darkTheme: ThemeData(
        brightness: Brightness.dark,
        useMaterial3: true,
        colorSchemeSeed: Colors.green,
        scaffoldBackgroundColor: const Color(0xFF0F172A),
      ),

      // ⭐ FIRST OPEN LOGIC
      initialRoute: widget.isFirstLaunch ? '/' : '/login',

      routes: {
        '/': (context) => WelcomePage(onThemeToggle: toggleTheme),
        '/login': (context) => const LoginPage(),
      },
    );
  }
}
