import 'package:flutter/material.dart';
import '../Services/api_service.dart';

class SmartRecommendationWidget extends StatefulWidget {
  final Function(Map<String, dynamic>)
  onLogFood; // Gọi hàm logFood của bạn khi bấm nút

  const SmartRecommendationWidget({Key? key, required this.onLogFood})
    : super(key: key);

  @override
  State<SmartRecommendationWidget> createState() =>
      _SmartRecommendationWidgetState();
}

class _SmartRecommendationWidgetState extends State<SmartRecommendationWidget> {
  bool _isLoading = true;
  String _suggestedMealType = 'lunch';
  String _timingReason = '';
  List<dynamic> _suggestions = [];
  Map<String, dynamic>? _remainingNutrients;

  @override
  void initState() {
    super.initState();
    _loadRecommendations();
  }

  Future<void> _loadRecommendations() async {
    setState(() => _isLoading = true);

    // 1. Gọi API xem bây giờ nên ăn bữa nào
    final timingRes = await ApiService()
        .getMealTimingSuggestion(); // Dùng instance ApiService của bạn
    if (timingRes != null) {
      _suggestedMealType = timingRes['suggested_meal_type'] ?? 'lunch';
      _timingReason = timingRes['reason'] ?? '';

      // 2. Gọi API lấy gợi ý món ăn cho bữa đó
      final mealRes = await ApiService().getNextMealRecommendations(
        _suggestedMealType,
      );
      if (mealRes != null) {
        _suggestions = mealRes['suggestions'] ?? [];
        _remainingNutrients = mealRes['remaining_nutrients'];
      }
    }

    if (mounted) {
      setState(() => _isLoading = false);
    }
  }

  String _translateMealType(String mealType) {
    switch (mealType) {
      case 'breakfast':
        return 'Bữa sáng';
      case 'lunch':
        return 'Bữa trưa';
      case 'dinner':
        return 'Bữa tối';
      case 'snack':
        return 'Bữa phụ';
      default:
        return 'Bữa ăn';
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_suggestions.isEmpty) {
      return const SizedBox.shrink(); // Ẩn widget nếu không có gợi ý
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // Tiêu đề
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16.0, vertical: 8.0),
          child: Row(
            children: [
              const Icon(Icons.auto_awesome, color: Colors.amber),
              const SizedBox(width: 8),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      "Gợi ý cho ${_translateMealType(_suggestedMealType)}",
                      style: const TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    Text(
                      _timingReason,
                      style: TextStyle(fontSize: 13, color: Colors.grey[600]),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),

        // Danh sách trượt ngang
        SizedBox(
          height: 220,
          child: ListView.builder(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 12),
            itemCount: _suggestions.length,
            itemBuilder: (context, index) {
              final food = _suggestions[index];
              final confidence = (food['confidence'] as double) * 100;
              final nutrition = food['nutrition_per_100g'];

              return Container(
                width: 260,
                margin: const EdgeInsets.symmetric(horizontal: 4, vertical: 8),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(16),
                  boxShadow: [
                    BoxShadow(
                      color: Colors.black.withOpacity(0.05),
                      blurRadius: 10,
                      offset: const Offset(0, 4),
                    ),
                  ],
                ),
                child: Padding(
                  padding: const EdgeInsets.all(16.0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      // Tên món + Badge % phù hợp
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Expanded(
                            child: Text(
                              food['name_vi'] ?? 'Món ăn',
                              style: const TextStyle(
                                fontWeight: FontWeight.bold,
                                fontSize: 16,
                              ),
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                            ),
                          ),
                          Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 6,
                              vertical: 4,
                            ),
                            decoration: BoxDecoration(
                              color: Colors.green.withOpacity(0.1),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Text(
                              "${confidence.toInt()}% Match",
                              style: const TextStyle(
                                color: Colors.green,
                                fontWeight: FontWeight.bold,
                                fontSize: 12,
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),

                      // Lý do (Rule-based từ backend)
                      Text(
                        food['reason'] ?? '',
                        style: TextStyle(fontSize: 13, color: Colors.grey[700]),
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                      ),
                      const Spacer(),

                      // Nút Log Food
                      Row(
                        crossAxisAlignment: CrossAxisAlignment.end,
                        children: [
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  "Khẩu phần: ${food['serving_suggestion']}",
                                  style: const TextStyle(
                                    fontSize: 12,
                                    fontWeight: FontWeight.w500,
                                  ),
                                  maxLines:
                                      2, // Cho phép xuống dòng nếu chữ quá dài
                                  overflow: TextOverflow
                                      .ellipsis, // Thêm dấu ... nếu không đủ chỗ
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  "${nutrition['calories'].toInt()} kcal",
                                  style: const TextStyle(
                                    fontSize: 12,
                                    color: Colors.orange,
                                    fontWeight: FontWeight.bold,
                                  ),
                                ),
                              ],
                            ),
                          ),

                          const SizedBox(width: 8),

                          ElevatedButton(
                            style: ElevatedButton.styleFrom(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 12,
                                vertical: 0,
                              ),
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(8),
                              ),
                            ),
                            onPressed: () {
                              // Gọi hàm xử lý Log Food bạn truyền từ Widget cha
                              widget.onLogFood({
                                'food_id': food['food_id'],
                                'name': food['name_vi'],
                                'meal_type': _suggestedMealType,
                                'date': DateTime.now().toIso8601String().split(
                                  'T',
                                )[0],
                                'quantity': 1.0, // Mặc định 1 serving
                                // Truyền thêm macro nếu backend cần lưu snapshot
                                'cal': nutrition['calories'],
                                'protein': nutrition['protein'],
                                'carbs': nutrition['carbs'],
                                'fat': nutrition['fat'],
                              });
                            },
                            child: const Text("Ăn"),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              );
            },
          ),
        ),
      ],
    );
  }
}
