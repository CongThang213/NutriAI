import 'package:demo/pages/basic_info_pages.dart';
import 'package:flutter/material.dart';
import 'dart:math' as math;
import 'package:font_awesome_flutter/font_awesome_flutter.dart';

class WelcomePage extends StatefulWidget {
  const WelcomePage({super.key});

  @override
  State<WelcomePage> createState() => _NutriAIAppState();
}

class _NutriAIAppState extends State<WelcomePage> {
  ThemeMode _themeMode = ThemeMode.light;

  void _toggleTheme() {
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
      themeMode: _themeMode,
      theme: ThemeData(
        useMaterial3: true,
        brightness: Brightness.light,
        scaffoldBackgroundColor: Colors.white,
        colorSchemeSeed: const Color(0xFF10B981),
      ),
      darkTheme: ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF0F172A),
        colorSchemeSeed: const Color(0xFF10B981),
      ),
      home: OnboardingScreen(onThemeToggle: _toggleTheme),
    );
  }
}

class OnboardingScreen extends StatefulWidget {
  final VoidCallback onThemeToggle;
  const OnboardingScreen({super.key, required this.onThemeToggle});

  @override
  State<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends State<OnboardingScreen>
    with TickerProviderStateMixin {
  late AnimationController _pulseController;
  late AnimationController _floatController;

  @override
  void initState() {
    super.initState();
    _pulseController = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 4),
    )..repeat();

    _floatController = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 3),
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _pulseController.dispose();
    _floatController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final primaryColor = const Color(0xFF10B981);

    return Scaffold(
      body: Stack(
        children: [
          Positioned(
            top: -100,
            left: -50,
            child: _buildBlob(primaryColor.withOpacity(0.1)),
          ),
          Positioned(
            bottom: -50,
            right: -50,
            child: _buildBlob(primaryColor.withOpacity(0.1)),
          ),
          SafeArea(
            child: Column(
              children: [
                Padding(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 24.0,
                    vertical: 8.0,
                  ),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text(
                        "9:41",
                        style: TextStyle(
                          fontWeight: FontWeight.bold,
                          fontSize: 14,
                        ),
                      ),
                      Row(
                        children: const [
                          Icon(Icons.signal_cellular_alt, size: 16),
                          SizedBox(width: 4),
                          Icon(Icons.wifi, size: 16),
                          SizedBox(width: 4),
                          Icon(Icons.battery_full, size: 18),
                        ],
                      ),
                    ],
                  ),
                ),

                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 32.0),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        _buildHeroSection(isDark, primaryColor),
                        const SizedBox(height: 48),
                        Text(
                          "Chào mừng đến với NutriAI",
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontSize: 32,
                            fontWeight: FontWeight.w800,
                            letterSpacing: -1,
                            color: isDark
                                ? Colors.white
                                : const Color(0xFF0F172A),
                          ),
                        ),
                        const SizedBox(height: 16),
                        Text(
                          "Người đồng hành dinh dưỡng thông minh của bạn",
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontSize: 16,
                            fontWeight: FontWeight.w500,
                            color: isDark
                                ? Colors.blueGrey[400]
                                : Colors.grey[600],
                            height: 1.5,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.all(32.0),
                  child: Column(
                    children: [
                      _buildPrimaryButton(primaryColor),
                      const SizedBox(height: 24),
                      _buildPageIndicator(primaryColor, isDark),
                    ],
                  ),
                ),
                Container(
                  width: 120,
                  height: 5,
                  margin: const EdgeInsets.only(bottom: 8),
                  decoration: BoxDecoration(
                    color: isDark ? Colors.blueGrey[700] : Colors.grey[300],
                    borderRadius: BorderRadius.circular(10),
                  ),
                ),
              ],
            ),
          ),
          Positioned(
            top: 60,
            right: 20,
            child: FloatingActionButton.small(
              onPressed: widget.onThemeToggle,
              backgroundColor: isDark ? const Color(0xFF1E293B) : Colors.white,
              elevation: 4,
              shape: const CircleBorder(),
              child: Icon(
                isDark ? Icons.light_mode : Icons.dark_mode,
                color: isDark ? Colors.yellow[400] : Colors.blueGrey[700],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildBlob(Color color) {
    return Container(
      width: 300,
      height: 300,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        gradient: RadialGradient(colors: [color, color.withOpacity(0)]),
      ),
    );
  }

  Widget _buildHeroSection(bool isDark, Color primaryColor) {
    return SizedBox(
      width: 280,
      height: 280,
      child: Stack(
        alignment: Alignment.center,
        children: [
          _buildPulseCircle(1.0, primaryColor.withOpacity(0.1)),
          _buildPulseCircle(0.7, primaryColor.withOpacity(0.1)),

          Transform.rotate(
            angle: 3 * (math.pi / 180),
            child: Container(
              width: 200,
              height: 200,
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(48),
                boxShadow: [
                  BoxShadow(
                    color: primaryColor.withOpacity(0.2),
                    blurRadius: 30,
                    offset: const Offset(0, 10),
                  ),
                ],
              ),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(48),
                child: Image.network(
                  "https://lh3.googleusercontent.com/aida-public/AB6AXuBCY-irF0qtt08HHGlAn3nVDSc_5cMT7cNDyZI48OPwnov343eJY6XyRF4slUYQELiXzeSM-N-3U61Hf_N77uvcPUsK-rZdXyaD29dZxmldtT5MY0Iym2_434TCaZWFQLfSyFbMMfH6Bp2iSuPyrGCqJgegihamjcaVrcX9fAS9kvIFpUwxrogRf-3WWh1LV8pMGEekpgg8jTeo2vcvj_fjdxiAXkQPOBvPHxK-r-w7SzaZMmLC7quwTeBqUguvYH_hXJmNMibhNEs",
                  fit: BoxFit.cover,
                  errorBuilder: (context, error, stackTrace) => Container(
                    color: Colors.grey[200],
                    child: const Icon(
                      Icons.restaurant,
                      size: 50,
                      color: Colors.grey,
                    ),
                  ),
                ),
              ),
            ),
          ),

          Positioned(
            top: 10,
            right: 10,
            child: _buildFloatingIcon(Icons.auto_awesome, primaryColor, isDark),
          ),

          Positioned(
            bottom: 0,
            left: 10,
            child: _buildFloatingIcon(
              FontAwesomeIcons.appleWhole,
              primaryColor,
              isDark,
              delay: true,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPulseCircle(double scaleStart, Color color) {
    return AnimatedBuilder(
      animation: _pulseController,
      builder: (context, child) {
        double scale = scaleStart + (_pulseController.value * 0.3);
        return Transform.scale(
          scale: scale,
          child: Container(
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              border: Border.all(color: color, width: 2),
            ),
          ),
        );
      },
    );
  }

  Widget _buildFloatingIcon(
    IconData icon,
    Color color,
    bool isDark, {
    bool delay = false,
  }) {
    return AnimatedBuilder(
      animation: _floatController,
      builder: (context, child) {
        double offset =
            math.sin(
              (_floatController.value + (delay ? 0.5 : 0)) * math.pi * 2,
            ) *
            5;
        return Transform.translate(
          offset: Offset(0, offset),
          child: Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: isDark ? const Color(0xFF1E293B) : Colors.white,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: color.withOpacity(0.1)),
              boxShadow: const [
                BoxShadow(
                  color: Colors.black12,
                  blurRadius: 10,
                  offset: Offset(0, 4),
                ),
              ],
            ),
            child: Icon(icon, color: color, size: 28),
          ),
        );
      },
    );
  }

  Widget _buildPrimaryButton(Color color) {
    return InkWell(
      onTap: () {
        Navigator.push(
          context,
          MaterialPageRoute(builder: (context) => const BasicInfoPages()),
        );
      },
      borderRadius: BorderRadius.circular(20),
      child: Container(
        width: double.infinity,
        padding: const EdgeInsets.symmetric(vertical: 18),
        decoration: BoxDecoration(
          color: color,
          borderRadius: BorderRadius.circular(20),
          boxShadow: [
            BoxShadow(
              color: color.withOpacity(0.3),
              blurRadius: 20,
              offset: const Offset(0, 10),
            ),
          ],
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: const [
            Text(
              "Tiếp tục",
              style: TextStyle(
                color: Colors.white,
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),
            SizedBox(width: 8),
            Icon(Icons.arrow_forward, color: Colors.white),
          ],
        ),
      ),
    );
  }

  Widget _buildPageIndicator(Color color, bool isDark) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Container(
          width: 32,
          height: 6,
          decoration: BoxDecoration(
            color: color,
            borderRadius: BorderRadius.circular(10),
          ),
        ),
        const SizedBox(width: 8),
        _buildDot(isDark),
        const SizedBox(width: 8),
        _buildDot(isDark),
        const SizedBox(width: 8),
        _buildDot(isDark),
      ],
    );
  }

  Widget _buildDot(bool isDark) {
    return Container(
      width: 8,
      height: 6,
      decoration: BoxDecoration(
        color: isDark ? const Color(0xFF334155) : const Color(0xFFE2E8F0),
        borderRadius: BorderRadius.circular(10),
      ),
    );
  }
}

extension SlateColors on Colors {
  static const Map<int, Color> slateAlpha = {
    400: Color(0xFF94A3B8),
    700: Color(0xFF334155),
  };
}
