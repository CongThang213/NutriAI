import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:demo/services/api_service.dart';

class UserMemoryPage extends StatefulWidget {
  const UserMemoryPage({super.key});

  @override
  State<UserMemoryPage> createState() => _UserMemoryPageState();
}

class _UserMemoryPageState extends State<UserMemoryPage> {
  final ApiService _apiService = ApiService();
  bool _isLoading = true;
  Map<String, dynamic>? _memoryData;

  @override
  void initState() {
    super.initState();
    _fetchMemory();
  }

  Future<void> _fetchMemory() async {
    setState(() => _isLoading = true);
    final result = await _apiService.getUserMemory();
    if (result['success']) {
      setState(() {
        _memoryData = result['data'];
        _isLoading = false;
      });
    } else {
      setState(() => _isLoading = false);
      // Bạn có thể xử lý hiển thị thông báo lỗi ở đây
    }
  }

  // --- Xử lý Export ---
  Future<void> _handleExport() async {
    final result = await _apiService.exportUserMemory();
    if (result['success']) {
      final jsonString = const JsonEncoder.withIndent(
        '  ',
      ).convert(result['data']);

      // Hiển thị Dialog chứa chuỗi JSON để người dùng copy
      if (!mounted) return;
      showDialog(
        context: context,
        builder: (context) => AlertDialog(
          title: const Text("Dữ liệu của bạn (JSON)"),
          content: SingleChildScrollView(
            child: SelectableText(
              jsonString,
              style: const TextStyle(fontFamily: 'monospace', fontSize: 12),
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: const Text("Đóng"),
            ),
          ],
        ),
      );
    }
  }

  // --- Xử lý Import ---
  void _showImportDialog() {
    final TextEditingController textController = TextEditingController();

    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text("Nhập dữ liệu (Import)"),
        content: TextField(
          controller: textController,
          maxLines: 6,
          decoration: const InputDecoration(
            hintText: 'Dán chuỗi JSON của bạn vào đây...',
            border: OutlineInputBorder(),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text("Hủy", style: TextStyle(color: Colors.grey)),
          ),
          ElevatedButton(
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xFF27AE60),
            ),
            onPressed: () async {
              try {
                final parsedJson = jsonDecode(textController.text);
                final knowledge = parsedJson['knowledge'] ?? {};
                final notes = parsedJson['notes'];

                Navigator.pop(context); // Đóng dialog

                // Gọi API import
                final result = await _apiService.importUserMemory(
                  knowledge,
                  notes,
                );
                if (result['success']) {
                  _fetchMemory(); // Tải lại dữ liệu mới
                  if (mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(content: Text("Nhập dữ liệu thành công!")),
                    );
                  }
                }
              } catch (e) {
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text("JSON không hợp lệ!")),
                );
              }
            },
            child: const Text("Lưu", style: TextStyle(color: Colors.white)),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text(
          "Bộ nhớ AI Chef",
          style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18),
        ),
        centerTitle: true,
        backgroundColor: Colors.white,
        elevation: 1,
        iconTheme: const IconThemeData(color: Colors.black),
      ),
      backgroundColor: const Color(0xFFF3F4F6),
      body: _isLoading
          ? const Center(
              child: CircularProgressIndicator(color: Color(0xFF27AE60)),
            )
          : _memoryData == null
          ? const Center(child: Text("Chưa có dữ liệu bộ nhớ."))
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                _buildInfoCard(),
                const SizedBox(height: 20),

                // Nút Export / Import
                Row(
                  children: [
                    Expanded(
                      child: ElevatedButton.icon(
                        icon: const Icon(
                          Icons.download,
                          size: 18,
                          color: Colors.white,
                        ),
                        label: const Text(
                          "Trích xuất",
                          style: TextStyle(color: Colors.white),
                        ),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.blueAccent,
                          padding: const EdgeInsets.symmetric(vertical: 12),
                        ),
                        onPressed: _handleExport,
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: ElevatedButton.icon(
                        icon: const Icon(
                          Icons.upload,
                          size: 18,
                          color: Colors.white,
                        ),
                        label: const Text(
                          "Nhập liệu",
                          style: TextStyle(color: Colors.white),
                        ),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.orange,
                          padding: const EdgeInsets.symmetric(vertical: 12),
                        ),
                        onPressed: _showImportDialog,
                      ),
                    ),
                  ],
                ),
              ],
            ),
    );
  }

  // Tiện ích hiển thị thông tin AI đang nhớ
  Widget _buildInfoCard() {
    final knowledge = _memoryData?['knowledge'] ?? {};
    final healthStatus = knowledge['health_status'] ?? 'normal';
    final waterTracking = knowledge['water_tracking'] ?? {};
    final dailyTarget = waterTracking['daily_target_ml'] ?? 2200;

    return Card(
      elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Row(
              children: [
                Icon(Icons.memory, color: Color(0xFF27AE60)),
                SizedBox(width: 8),
                Text(
                  "AI đang ghi nhớ về bạn:",
                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                ),
              ],
            ),
            const Divider(height: 30),

            _buildDetailRow(
              "Sức khỏe hiện tại",
              _translateHealth(healthStatus),
            ),
            const SizedBox(height: 12),
            _buildDetailRow("Mục tiêu uống nước", "$dailyTarget ml/ngày"),
            const SizedBox(height: 12),
            _buildDetailRow(
              "Ghi chú cá nhân",
              _memoryData?['notes'] ?? "Không có ghi chú",
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildDetailRow(String label, String value) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(label, style: TextStyle(color: Colors.grey.shade700)),
        Text(value, style: const TextStyle(fontWeight: FontWeight.bold)),
      ],
    );
  }

  String _translateHealth(String status) {
    switch (status) {
      case 'sick_light':
        return "Cảm nhẹ 🤒";
      case 'sick_moderate':
        return "Đang ốm 🤧";
      case 'recovery':
        return "Đang hồi phục 💪";
      default:
        return "Bình thường 😊";
    }
  }
}
