import 'package:flutter/material.dart';
import 'package:demo/pages/signup_page.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'DashBoard_pages.dart';
import 'package:demo/services/api_service.dart';

final Color gradientTop = Color(0xFF63E6D6);
final Color gradientBottom = Color(0xFF4AA7F8);

class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final TextEditingController _usernameController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();

  final ApiService _apiService = ApiService();
  bool _isLoading = false;

  InputDecoration underlineInput(String hint, IconData icon) {
    return InputDecoration(
      hintText: hint,
      hintStyle: TextStyle(color: Colors.white70, fontSize: 14),
      prefixIcon: Icon(icon, color: Colors.white70, size: 20),
      enabledBorder: UnderlineInputBorder(
        borderSide: BorderSide(color: Colors.white30, width: 1),
      ),
      focusedBorder: UnderlineInputBorder(
        borderSide: BorderSide(color: Colors.white, width: 1.4),
      ),
      contentPadding: const EdgeInsets.symmetric(vertical: 18),
    );
  }

  Future<void> _login() async {
    final username = _usernameController.text.trim();
    final password = _passwordController.text.trim();

    if (username.isEmpty || password.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("Vui lòng nhập đầy đủ thông tin")),
      );
      return;
    }

    setState(() {
      _isLoading = true;
    });

    final result = await _apiService.login(username, password);
    if (!mounted) return;
    setState(() {
      _isLoading = false;
    });

    if (result['success']) {
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(builder: (context) => const DashboardPages()),
      );
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(result['message'] ?? "Đăng nhập thất bại"),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  Widget _buildLoginForm() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const SizedBox(height: 50),
        Text(
              "Login with your Account",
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
            .slideX(
              begin: -0.15,
              end: 0,
              duration: 450.ms,
              curve: Curves.easeOut,
            ),

        const SizedBox(height: 40),

        TextField(
          controller: _usernameController,
          style: const TextStyle(color: Colors.white, fontSize: 16),
          decoration: underlineInput("User Name", Icons.person),
          cursorColor: Colors.white,
        ),
        const SizedBox(height: 20),

        TextField(
          controller: _passwordController,
          style: const TextStyle(color: Colors.white, fontSize: 16),
          obscureText: true,
          decoration: underlineInput("Password", Icons.lock),
          cursorColor: Colors.white,
        ),

        const SizedBox(height: 30),

        Center(
          child: SizedBox(
            width: 250,
            child: ElevatedButton(
              onPressed: _isLoading ? null : _login,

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
                      width: 24,
                      height: 24,
                      child: CircularProgressIndicator(
                        color:
                            gradientBottom, 
                        strokeWidth: 2.5,
                      ),
                    )
                  : Text(
                      "Sign In",
                      style: GoogleFonts.poppins(
                        fontSize: 18,
                        fontWeight: FontWeight.w600,
                        color: gradientBottom,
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
              "Don't have account?",
              style: TextStyle(color: Colors.white70),
            ),
            TextButton(
              onPressed: () {
                Navigator.of(context).push(
                  MaterialPageRoute(builder: (context) => const SignUpPage()),
                );
              },
              child: const Text(
                " Sign up",
                style: TextStyle(
                  color: Colors.white,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ),
          ],
        ),
      ],
    );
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
            child: _buildLoginForm(),
          ),
        ),
      ),
    );
  }
}
