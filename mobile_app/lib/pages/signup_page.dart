import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:demo/pages/login_page.dart';
import 'package:demo/services/api_service.dart';
import 'package:demo/pages/generate_meal_plan.dart';

final Color gradientTop = const Color(0xFF9BE7D1);
final Color gradientBottom = const Color(0xFF5CB0E8);

class SignUpPage extends StatefulWidget {
  const SignUpPage({super.key});

  @override
  State<SignUpPage> createState() => _SignUpPageState();
}

class _SignUpPageState extends State<SignUpPage> {
  final TextEditingController _fullNameController = TextEditingController();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();

  final ApiService _apiService = ApiService();
  bool _isLoading = false;

  InputDecoration underlineInput(String hint, IconData icon) {
    return InputDecoration(
      hintText: hint,
      hintStyle: const TextStyle(color: Colors.white70, fontSize: 14),
      prefixIcon: Icon(icon, color: Colors.white70, size: 20),
      enabledBorder: const UnderlineInputBorder(
        borderSide: BorderSide(color: Colors.white30, width: 1),
      ),
      focusedBorder: const UnderlineInputBorder(
        borderSide: BorderSide(color: Colors.white, width: 1.4),
      ),
      contentPadding: const EdgeInsets.symmetric(vertical: 18),
    );
  }

  // HÀM XỬ LÝ ĐĂNG KÝ
  Future<void> _register() async {
    final email = _emailController.text.trim();
    final password = _passwordController.text.trim();

    if (email.isEmpty || password.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Vui lòng nhập Email và Mật khẩu")),
      );
      return;
    }

    setState(() {
      _isLoading = true;
    });

    try {
      // Gọi hàm tổng hợp: Register -> Login -> Profile -> Goal -> Generate Plan
      final result = await _apiService.registerWithDraft(email, password);

      if (!mounted) return;

      if (result['success']) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text("Chào mừng bạn đến với NutriAI!"),
            backgroundColor: Colors.green,
          ),
        );

        // 💡 ĐÃ SỬA: Chuyển thẳng vào màn hình chính luôn (vì đã login ngầm có token rồi)
        // Chú ý: Cần import 'package:demo/pages/meal_plan_pages.dart'; ở trên đầu file
        Navigator.pushAndRemoveUntil(
          context,
          MaterialPageRoute(builder: (context) => const GenerateMealPlanScreen()),
          (route) => false, // Xóa lịch sử trang đăng ký để không back lại được
        );
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(result['message'] ?? "Đăng ký thất bại"),
            backgroundColor: Colors.red,
          ),
        );
      }
    } catch (e) {
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text("Lỗi kết nối: $e")));
    } finally {
      if (mounted) {
        setState(() {
          _isLoading = false;
        });
      }
    }
  }

  @override
  void dispose() {
    _fullNameController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        width: double.infinity,
        height: double.infinity,
        decoration: BoxDecoration(
          gradient: LinearGradient(
            colors: [gradientTop, gradientBottom],
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
          ),
        ),
        child: SafeArea(
          child: SingleChildScrollView(
            padding: const EdgeInsets.symmetric(horizontal: 38, vertical: 38),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const SizedBox(height: 50),
                Text(
                      "Create your\nAccount",
                      style: GoogleFonts.poppins(
                        color: Colors.white,
                        fontSize: 40,
                        fontWeight: FontWeight.w700,
                        height: 0.95,
                        letterSpacing: -0.5,
                      ),
                    )
                    .animate()
                    .fadeIn(duration: 450.ms)
                    .slideX(begin: 0.15, end: 0, duration: 450.ms),
                const SizedBox(height: 40),

                TextField(
                  controller: _fullNameController,
                  style: const TextStyle(color: Colors.white, fontSize: 16),
                  decoration: underlineInput("Full Name", Icons.person),
                  cursorColor: Colors.white,
                ),
                const SizedBox(height: 18),

                TextField(
                  controller: _emailController,
                  style: const TextStyle(color: Colors.white, fontSize: 16),
                  decoration: underlineInput("example@gmail.com", Icons.email),
                  cursorColor: Colors.white,
                ),
                const SizedBox(height: 18),

                TextField(
                  controller: _passwordController,
                  style: const TextStyle(color: Colors.white, fontSize: 16),
                  obscureText: true,
                  decoration: underlineInput("Password", Icons.lock),
                  cursorColor: Colors.white,
                ),
                const SizedBox(height: 35),

                Center(
                  child: SizedBox(
                    width: 250,
                    child: ElevatedButton(
                      onPressed: _isLoading ? null : _register,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.white,
                        foregroundColor: Colors.black87,
                        elevation: 8,
                        shadowColor: Colors.black26,
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(30),
                        ),
                      ),
                      child: _isLoading
                          ? SizedBox(
                              height: 24,
                              width: 24,
                              child: CircularProgressIndicator(
                                color: gradientBottom,
                                strokeWidth: 2.5,
                              ),
                            )
                          : Text(
                              "Sign Up",
                              style: GoogleFonts.poppins(
                                fontSize: 18,
                                fontWeight: FontWeight.w600,
                                color: const Color(0xFF4AA7F8),
                              ),
                            ),
                    ),
                  ),
                ),
                const SizedBox(height: 20),

                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Text(
                      "Already have an account?",
                      style: TextStyle(color: Colors.white70),
                    ),
                    TextButton(
                      onPressed: () {
                        Navigator.of(context).pushReplacement(
                          MaterialPageRoute(
                            builder: (context) => const LoginPage(),
                          ),
                        );
                      },
                      child: const Text(
                        " Sign in",
                        style: TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
