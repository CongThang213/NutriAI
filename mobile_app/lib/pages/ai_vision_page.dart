import 'dart:ui';
import 'package:flutter/material.dart';

class AIVisionScreen extends StatefulWidget {
  const AIVisionScreen({Key? key}) : super(key: key);

  @override
  State<AIVisionScreen> createState() => _AIVisionScreenState();
}

class _AIVisionScreenState extends State<AIVisionScreen>
    with SingleTickerProviderStateMixin {
  late AnimationController _scanController;
  bool isAnalyzing = false;

  @override
  void initState() {
    super.initState();
    // Tạo hiệu ứng thanh quét chạy liên tục 2.5s/vòng
    _scanController = AnimationController(
      duration: const Duration(milliseconds: 2500),
      vsync: this,
    )..repeat(reverse: true);
  }

  @override
  void dispose() {
    _scanController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    const Color primaryColor = Color(0xFF10B981); // Màu xanh Emerald chuẩn HTML

    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(
        children: [
          // 1. BACKGROUND CAMERA (Giả lập bằng ảnh đồ ăn)
          Positioned.fill(
            child: Image.network(
              'https://images.unsplash.com/photo-1504674900247-0877df9cc836?q=80&w=2070&auto=format&fit=crop',
              fit: BoxFit.cover,
            ),
          ),
          // Lớp phủ Gradient đen tối màu ở trên và dưới
          Positioned.fill(
            child: Container(
              decoration: const BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [Colors.black54, Colors.transparent, Colors.black87],
                  stops: [0.0, 0.4, 1.0],
                ),
              ),
            ),
          ),

          // 2. GIAO DIỆN CHÍNH (Nằm trong SafeArea)
          SafeArea(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                // --- TOP BAR ---
                Padding(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 20,
                    vertical: 10,
                  ),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      _buildGlassButton(Icons.arrow_back),
                      Row(
                        children: [
                          _buildGlassButton(Icons.flash_off),
                          const SizedBox(width: 16),
                          _buildGlassButton(Icons.flip_camera_ios),
                        ],
                      ),
                    ],
                  ),
                ),

                // --- CENTER: KHUNG QUÉT VIEWFINDER ---
                Column(
                  children: [
                    SizedBox(
                      width: 280,
                      height: 280,
                      child: Stack(
                        children: [
                          // 4 Góc bo viền
                          _buildCorner(top: 0, left: 0, isTopLeft: true),
                          _buildCorner(top: 0, right: 0, isTopRight: true),
                          _buildCorner(bottom: 0, left: 0, isBottomLeft: true),
                          _buildCorner(
                            bottom: 0,
                            right: 0,
                            isBottomRight: true,
                          ),

                          // Thanh quét (Scan line) di chuyển
                          AnimatedBuilder(
                            animation: _scanController,
                            builder: (context, child) {
                              return Positioned(
                                top:
                                    _scanController.value *
                                    276, // 280 - độ dày của thanh
                                left: 0,
                                right: 0,
                                child: Container(
                                  height: 3,
                                  decoration: BoxDecoration(
                                    color: primaryColor,
                                    boxShadow: [
                                      BoxShadow(
                                        color: primaryColor.withOpacity(0.8),
                                        blurRadius: 15,
                                        spreadRadius: 2,
                                      ),
                                    ],
                                  ),
                                ),
                              );
                            },
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 32),
                    // Nút nhắc nhở
                    ClipRRect(
                      borderRadius: BorderRadius.circular(30),
                      child: BackdropFilter(
                        filter: ImageFilter.blur(sigmaX: 5, sigmaY: 5),
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 20,
                            vertical: 8,
                          ),
                          decoration: BoxDecoration(
                            color: Colors.black.withOpacity(0.4),
                            borderRadius: BorderRadius.circular(30),
                            border: Border.all(
                              color: Colors.white.withOpacity(0.1),
                            ),
                          ),
                          child: const Text(
                            'Đặt món ăn trong khung',
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 14,
                              fontWeight: FontWeight.w500,
                            ),
                          ),
                        ),
                      ),
                    ),
                  ],
                ),

                // --- BOTTOM BAR ---
                Padding(
                  padding: const EdgeInsets.only(
                    bottom: 30,
                    left: 24,
                    right: 24,
                  ),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    crossAxisAlignment: CrossAxisAlignment.center,
                    children: [
                      // Thư viện
                      Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Container(
                            width: 48,
                            height: 48,
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(12),
                              border: Border.all(
                                color: Colors.white.withOpacity(0.2),
                                width: 2,
                              ),
                              image: const DecorationImage(
                                image: NetworkImage(
                                  'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?q=80&w=200&auto=format&fit=crop',
                                ),
                                fit: BoxFit.cover,
                              ),
                            ),
                          ),
                          const SizedBox(height: 6),
                          const Text(
                            'Thư viện',
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 12,
                              fontWeight: FontWeight.w500,
                            ),
                          ),
                        ],
                      ),

                      // Nút chụp (Bấm vào sẽ hiện Overlay)
                      GestureDetector(
                        onTap: () {
                          setState(() {
                            isAnalyzing = true;
                          });
                        },
                        child: Container(
                          width: 80,
                          height: 80,
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(color: Colors.white, width: 4),
                          ),
                          child: Center(
                            child: Container(
                              width: 64,
                              height: 64,
                              decoration: const BoxDecoration(
                                shape: BoxShape.circle,
                                color: Colors.white,
                              ),
                            ),
                          ),
                        ),
                      ),

                      // Cài đặt
                      Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          _buildGlassButton(Icons.settings),
                          const SizedBox(height: 6),
                          const Text(
                            'Cài đặt',
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 12,
                              fontWeight: FontWeight.w500,
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),

          // 3. OVERLAY ĐANG PHÂN TÍCH (Chỉ hiện khi bấm nút chụp)
          if (isAnalyzing)
            Positioned.fill(
              child: ClipRect(
                child: BackdropFilter(
                  filter: ImageFilter.blur(sigmaX: 10, sigmaY: 10),
                  child: Container(
                    color: Colors.black.withOpacity(0.8),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        // Icon xoay xoay
                        SizedBox(
                          width: 100,
                          height: 100,
                          child: Stack(
                            alignment: Alignment.center,
                            children: [
                              SizedBox(
                                width: 100,
                                height: 100,
                                child: CircularProgressIndicator(
                                  valueColor: AlwaysStoppedAnimation<Color>(
                                    primaryColor,
                                  ),
                                  strokeWidth: 4,
                                ),
                              ),
                              Icon(
                                Icons.auto_awesome,
                                color: primaryColor,
                                size: 40,
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: 24),
                        const Text(
                          'Đang phân tích...',
                          style: TextStyle(
                            color: Colors.white,
                            fontSize: 22,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        const SizedBox(height: 8),
                        const Text(
                          'AI đang nhận diện món ăn của bạn,\nvui lòng đợi trong giây lát.',
                          textAlign: TextAlign.center,
                          style: TextStyle(color: Colors.white54, fontSize: 14),
                        ),
                        const SizedBox(height: 40),

                        // Fake Loading bar
                        Container(
                          width: 200,
                          height: 6,
                          decoration: BoxDecoration(
                            color: Colors.white.withOpacity(0.1),
                            borderRadius: BorderRadius.circular(10),
                          ),
                          alignment: Alignment.centerLeft,
                          child: LayoutBuilder(
                            builder: (context, constraints) {
                              return AnimatedContainer(
                                duration: const Duration(seconds: 2),
                                width:
                                    constraints.maxWidth *
                                    0.6, // Dừng ở 60% cho đẹp
                                height: 6,
                                decoration: BoxDecoration(
                                  color: primaryColor,
                                  borderRadius: BorderRadius.circular(10),
                                ),
                              );
                            },
                          ),
                        ),

                        const SizedBox(height: 60),
                        TextButton(
                          onPressed: () {
                            setState(() {
                              isAnalyzing = false; // Tắt overlay
                            });
                          },
                          child: const Text(
                            'Hủy bỏ',
                            style: TextStyle(
                              color: Colors.white54,
                              fontSize: 16,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }

  // Hàm tạo nút bấm mờ (Glassmorphism)
  Widget _buildGlassButton(IconData icon) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(50),
      child: BackdropFilter(
        filter: ImageFilter.blur(sigmaX: 10, sigmaY: 10),
        child: Container(
          width: 48,
          height: 48,
          decoration: BoxDecoration(
            color: Colors.black.withOpacity(0.3),
            shape: BoxShape.circle,
            border: Border.all(color: Colors.white.withOpacity(0.1)),
          ),
          child: Icon(icon, color: Colors.white, size: 24),
        ),
      ),
    );
  }

  // Hàm tạo 4 góc của Viewfinder
  Widget _buildCorner({
    double? top,
    double? bottom,
    double? left,
    double? right,
    bool isTopLeft = false,
    bool isTopRight = false,
    bool isBottomLeft = false,
    bool isBottomRight = false,
  }) {
    return Positioned(
      top: top,
      bottom: bottom,
      left: left,
      right: right,
      child: Container(
        width: 40,
        height: 40,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.only(
            topLeft: isTopLeft ? const Radius.circular(12) : Radius.zero,
            topRight: isTopRight ? const Radius.circular(12) : Radius.zero,
            bottomLeft: isBottomLeft ? const Radius.circular(12) : Radius.zero,
            bottomRight: isBottomRight
                ? const Radius.circular(12)
                : Radius.zero,
          ),
          border: Border(
            top: isTopLeft || isTopRight
                ? const BorderSide(color: Colors.white, width: 4)
                : BorderSide.none,
            bottom: isBottomLeft || isBottomRight
                ? const BorderSide(color: Colors.white, width: 4)
                : BorderSide.none,
            left: isTopLeft || isBottomLeft
                ? const BorderSide(color: Colors.white, width: 4)
                : BorderSide.none,
            right: isTopRight || isBottomRight
                ? const BorderSide(color: Colors.white, width: 4)
                : BorderSide.none,
          ),
        ),
      ),
    );
  }
}
