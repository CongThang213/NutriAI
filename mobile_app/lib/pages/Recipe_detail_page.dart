import 'package:flutter/material.dart';
import 'package:demo/models/recipe.dart';
import 'package:demo/services/api_service.dart';

class RecipeDetailPage extends StatefulWidget {
  final Recipe recipe; // Nhận dữ liệu sơ bộ từ màn hình danh sách
  const RecipeDetailPage({super.key, required this.recipe});

  @override
  State<RecipeDetailPage> createState() => _RecipeDetailScreenState();
}

class _RecipeDetailScreenState extends State<RecipeDetailPage> {
  late Recipe _currentRecipe; // Dữ liệu hiện tại của màn hình
  bool _isLoading = true;
  final ApiService _api = ApiService();

  @override
  void initState() {
    super.initState();
    // Gán dữ liệu tạm thời từ màn hình trước truyền sang để hiện ảnh/tên trước cho đẹp
    _currentRecipe = widget.recipe;
    _loadFullRecipe();
  }

  // Hàm lấy dữ liệu chi tiết đầy đủ (Nguyên liệu + Cách làm)
  Future<void> _loadFullRecipe() async {
    try {
      final fullData = await _api.getRecipeDetail(_currentRecipe.recipeId);
      if (fullData != null && mounted) {
        setState(() {
          _currentRecipe = fullData;
          _isLoading = false;
        });
      }
    } catch (e) {
      debugPrint("Lỗi tải chi tiết: $e");
      if (mounted) setState(() => _isLoading = false);
    }
  }

  // Hàm xử lý khi bấm nút Yêu thích
  Future<void> _toggleFavorite() async {
    // Logic: Gọi API Favorite ở đây
    // Sau đó cập nhật UI local
    setState(() {
      // Giả sử logic đơn giản là đảo ngược trạng thái
      // Bạn cần bổ sung field 'isFavorited' vào model Recipe
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: CustomScrollView(
        slivers: [
          // 1. Ảnh món ăn và các nút điều hướng
          SliverAppBar(
            expandedHeight: 300,
            pinned: true,
            actions: [
              IconButton(
                icon: Icon(
                  _currentRecipe.isFavorited
                      ? Icons.favorite
                      : Icons.favorite_border,
                  color: _currentRecipe.isFavorited ? Colors.red : Colors.white,
                ),
                onPressed: _toggleFavorite,
              ),
              IconButton(icon: const Icon(Icons.share), onPressed: () {}),
            ],
            flexibleSpace: FlexibleSpaceBar(
              background: Hero(
                tag: 'recipe-image-${_currentRecipe.recipeId}',
                child: Image.network(
                  _currentRecipe.imageUrl ?? '',
                  fit: BoxFit.cover,
                  errorBuilder: (c, e, s) => Container(
                    color: Colors.grey[300],
                    child: const Icon(Icons.restaurant),
                  ),
                ),
              ),
            ),
          ),

          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // 2. Tiêu đề và Category
                  Text(
                    _currentRecipe.category.toUpperCase(),
                    style: const TextStyle(
                      color: Colors.green,
                      fontWeight: FontWeight.bold,
                      letterSpacing: 1.2,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    _currentRecipe.nameVi,
                    style: const TextStyle(
                      fontSize: 26,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 16),

                  // 3. Panel Dinh dưỡng (Vẽ các ô chỉ số)
                  _buildNutritionGrid(),
                  const Divider(height: 40),

                  // 4. Danh sách Nguyên liệu
                  const Row(
                    children: [
                      Icon(
                        Icons.shopping_basket_outlined,
                        color: Colors.orange,
                      ),
                      SizedBox(width: 8),
                      Text(
                        "Nguyên liệu",
                        style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),

                  if (_isLoading)
                    const Center(
                      child: Padding(
                        padding: EdgeInsets.all(20),
                        child: CircularProgressIndicator(),
                      ),
                    )
                  else if (_currentRecipe.ingredients == null ||
                      _currentRecipe.ingredients!.isEmpty)
                    const Text("Không có thông tin nguyên liệu.")
                  else
                    ..._currentRecipe.ingredients!.map(
                      (ing) => _buildIngredientItem(ing),
                    ),

                  const SizedBox(height: 30),

                  // 5. Các bước thực hiện
                  const Row(
                    children: [
                      Icon(Icons.restaurant_menu, color: Colors.blue),
                      SizedBox(width: 8),
                      Text(
                        "Cách làm",
                        style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),

                  if (_isLoading)
                    const Text("Đang tải hướng dẫn...")
                  else
                    _buildInstructions(),

                  const SizedBox(height: 50), // Khoảng trống dưới cùng
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildNutritionGrid() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.grey[100],
        borderRadius: BorderRadius.circular(15),
      ),
      child: Row(
        // Đổi thành thế này để các ô chia đều không gian, không bị tràn
        children: [
          Expanded(
            child: _nutriItem(
              "Calories",
              "${_currentRecipe.calories.round()}",
              Colors.orange,
            ),
          ),
          Expanded(
            child: _nutriItem(
              "Protein",
              "${_currentRecipe.protein}g",
              Colors.blue,
            ),
          ),
          Expanded(
            child: _nutriItem(
              "Carbs",
              "${_currentRecipe.carbs}g",
              Colors.amber,
            ),
          ),
          Expanded(
            child: _nutriItem("Fat", "${_currentRecipe.fat}g", Colors.red),
          ),
        ],
      ),
    );
  }

  Widget _nutriItem(String label, String value, Color color) {
    return Column(
      children: [
        Text(
          value,
          style: TextStyle(
            color: color,
            fontWeight: FontWeight.bold,
            fontSize: 16,
          ),
        ),
        const SizedBox(height: 4),
        Text(label, style: const TextStyle(color: Colors.grey, fontSize: 11)),
      ],
    );
  }

  Widget _buildIngredientItem(RecipeIngredient ing) {
    return Container(
      margin: const EdgeInsets.only(bottom: 8),
      padding: const EdgeInsets.symmetric(vertical: 10, horizontal: 12),
      decoration: BoxDecoration(
        border: Border.all(color: Colors.grey[200]!),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Row(
        children: [
          const Icon(Icons.check_circle_outline, size: 18, color: Colors.green),
          const SizedBox(width: 12),
          // Phần tên nguyên liệu chiếm phần không gian còn lại
          Expanded(child: Text(ing.name, style: const TextStyle(fontSize: 15))),
          const SizedBox(width: 8),
          // Phần định lượng
          Text(
            "${ing.quantity} ${ing.unit}",
            style: const TextStyle(
              fontWeight: FontWeight.bold,
              color: Colors.black87,
            ),
            textAlign: TextAlign.right,
          ),
        ],
      ),
    );
  }

  Widget _buildInstructions() {
    if (_currentRecipe.instructionSteps == null) {
      return const Text("Đang cập nhật hướng dẫn từ đầu bếp...");
    }

    return Column(
      children: _currentRecipe.instructionSteps!.asMap().entries.map((entry) {
        int idx = entry.key;
        var step = entry.value;

        // Xử lý dữ liệu linh hoạt (vì Backend trả về Union: có thể là String hoặc Object)
        String text = step is String ? step : (step['text'] ?? '');
        int stepNumber = step is Map && step.containsKey('step')
            ? step['step']
            : idx + 1;

        return Padding(
          padding: const EdgeInsets.only(bottom: 20),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                width: 28,
                height: 28,
                decoration: const BoxDecoration(
                  color: Colors.green,
                  shape: BoxShape.circle,
                ),
                alignment: Alignment.center,
                child: Text(
                  "$stepNumber",
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.bold,
                    fontSize: 14,
                  ),
                ),
              ),
              const SizedBox(width: 15),
              Expanded(
                child: Text(
                  text,
                  style: const TextStyle(fontSize: 15, height: 1.5),
                ),
              ),
            ],
          ),
        );
      }).toList(),
    );
  }
}
