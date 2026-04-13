import 'package:flutter/material.dart';
import 'package:demo/models/recipe.dart';
import 'package:demo/services/api_service.dart';

class RecipeDetailPage extends StatefulWidget {
  final Recipe recipe;
  const RecipeDetailPage({super.key, required this.recipe});

  @override
  State<RecipeDetailPage> createState() => _RecipeDetailScreenState();
}

class _RecipeDetailScreenState extends State<RecipeDetailPage> {
  late Recipe _currentRecipe;
  bool _isLoading = true;
  final ApiService _api = ApiService();

  @override
  void initState() {
    super.initState();
    _currentRecipe = widget.recipe;
    _loadFullRecipe();
  }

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
      if (mounted) setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    // 💡 GIẢI PHÁP ẢNH MỚI: Mã hóa tên món và dùng LoremFlickr
    final String encodedName = Uri.encodeComponent(_currentRecipe.nameVi);
    final String dynamicImageUrl = _currentRecipe.imageUrl?.isNotEmpty == true
        ? _currentRecipe.imageUrl!
        : 'https://loremflickr.com/800/1200/food,cooking,$encodedName/all';

    return Scaffold(
      backgroundColor: Colors.white,
      body: CustomScrollView(
        slivers: [
          SliverAppBar(
            expandedHeight: 350,
            pinned: true,
            stretch: true,
            leading: _buildCircleBtn(
              Icons.arrow_back,
              () => Navigator.pop(context),
            ),
            actions: [
              _buildCircleBtn(
                _currentRecipe.isFavorited
                    ? Icons.favorite
                    : Icons.favorite_border,
                () {},
                iconColor: _currentRecipe.isFavorited
                    ? Colors.red
                    : Colors.black87,
              ),
              const SizedBox(width: 8),
              _buildCircleBtn(Icons.share, () {}),
              const SizedBox(width: 16),
            ],
            flexibleSpace: FlexibleSpaceBar(
              stretchModes: const [StretchMode.zoomBackground],
              background: Stack(
                fit: StackFit.expand,
                children: [
                  Hero(
                    tag: 'recipe-image-${_currentRecipe.recipeId}',
                    child: Image.asset(
                      'assets/images/default_recipe.jpg',
                      fit: BoxFit.cover,
                      // 💡 Thêm xử lý lỗi nếu không tìm thấy file asset
                      errorBuilder: (context, error, stackTrace) => Container(
                        color: Colors.grey[300],
                        child: const Icon(
                          Icons.restaurant,
                          size: 50,
                          color: Colors.grey,
                        ),
                      ),
                    ),
                  ),
                  // Lớp phủ Gradient (Overlay) giúp text và nút nổi bật hơn
                  const DecoratedBox(
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topCenter,
                        end: Alignment.bottomCenter,
                        colors: [
                          Colors.black45, // Mờ đậm ở đỉnh
                          Colors.transparent, // Trong suốt ở giữa
                          Colors.black54, // Mờ ở đáy ảnh
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
          SliverToBoxAdapter(
            child: Container(
              decoration: const BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.vertical(top: Radius.circular(30)),
              ),
              child: Padding(
                padding: const EdgeInsets.symmetric(
                  horizontal: 24,
                  vertical: 20,
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    _buildCategoryTag(),
                    const SizedBox(height: 12),
                    Text(
                      _currentRecipe.nameVi,
                      style: const TextStyle(
                        fontSize: 28,
                        fontWeight: FontWeight.w900,
                        height: 1.2,
                      ),
                    ),
                    const SizedBox(height: 20),
                    _buildNutritionPanel(),
                    const SizedBox(height: 30),
                    _buildSectionTitle(
                      Icons.shopping_bag_outlined,
                      "Nguyên liệu",
                      Colors.orange,
                    ),
                    const SizedBox(height: 16),
                    _buildIngredientList(),
                    const SizedBox(height: 35),
                    _buildSectionTitle(
                      Icons.restaurant_outlined,
                      "Các bước thực hiện",
                      Colors.blue,
                    ),
                    const SizedBox(height: 16),
                    _buildStepByStep(),
                    const SizedBox(height: 100),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCategoryTag() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: Colors.green.shade50,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Text(
        _currentRecipe.category.toUpperCase(),
        style: TextStyle(
          color: Colors.green.shade700,
          fontWeight: FontWeight.bold,
          fontSize: 12,
          letterSpacing: 1.1,
        ),
      ),
    );
  }

  Widget _buildNutritionPanel() {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.grey.shade50,
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: Colors.grey.shade100),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          _nutriDetail(
            "🔥 Calo",
            "${_currentRecipe.calories.round()}",
            Colors.orange,
          ),
          _nutriDetail("🥩 Đạm", "${_currentRecipe.protein}g", Colors.red),
          _nutriDetail("🍞 Carbs", "${_currentRecipe.carbs}g", Colors.blue),
          _nutriDetail("🥑 Béo", "${_currentRecipe.fat}g", Colors.amber),
        ],
      ),
    );
  }

  Widget _nutriDetail(String label, String value, Color color) {
    return Column(
      children: [
        Text(
          value,
          style: TextStyle(
            color: color,
            fontWeight: FontWeight.w900,
            fontSize: 18,
          ),
        ),
        const SizedBox(height: 4),
        Text(label, style: const TextStyle(color: Colors.grey, fontSize: 12)),
      ],
    );
  }

  Widget _buildSectionTitle(IconData icon, String title, Color color) {
    return Row(
      children: [
        Icon(icon, color: color, size: 24),
        const SizedBox(width: 10),
        Text(
          title,
          style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
        ),
      ],
    );
  }

  Widget _buildIngredientList() {
    if (_isLoading) return const LinearProgressIndicator();
    final ings = _currentRecipe.ingredients ?? [];
    return Column(
      children: ings
          .map(
            (ing) => Container(
              margin: const EdgeInsets.only(bottom: 12),
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.circular(16),
                border: Border.all(color: Colors.grey.shade100),
              ),
              child: Row(
                children: [
                  const Icon(Icons.check_circle, color: Colors.green, size: 18),
                  const SizedBox(width: 15),
                  Expanded(
                    child: Text(ing.name, style: const TextStyle(fontSize: 15)),
                  ),
                  Text(
                    "${ing.quantity} ${ing.unit}",
                    style: const TextStyle(fontWeight: FontWeight.bold),
                  ),
                ],
              ),
            ),
          )
          .toList(),
    );
  }

  Widget _buildStepByStep() {
    if (_isLoading) return const SizedBox();
    final steps = _currentRecipe.instructionSteps ?? [];
    return Column(
      children: steps.asMap().entries.map((entry) {
        int idx = entry.key;
        String text = entry.value is String
            ? entry.value
            : (entry.value['text'] ?? '');
        return IntrinsicHeight(
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Column(
                children: [
                  Container(
                    width: 30,
                    height: 30,
                    decoration: BoxDecoration(
                      color: Colors.blue,
                      borderRadius: BorderRadius.circular(8),
                    ),
                    alignment: Alignment.center,
                    child: Text(
                      "${idx + 1}",
                      style: const TextStyle(
                        color: Colors.white,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  if (idx != steps.length - 1)
                    Expanded(
                      child: Container(
                        width: 2,
                        color: Colors.blue.withOpacity(0.1),
                      ),
                    ),
                ],
              ),
              const SizedBox(width: 15),
              Expanded(
                child: Padding(
                  padding: const EdgeInsets.only(bottom: 24),
                  child: Text(
                    text,
                    style: const TextStyle(fontSize: 15, height: 1.6),
                  ),
                ),
              ),
            ],
          ),
        );
      }).toList(),
    );
  }

  Widget _buildCircleBtn(
    IconData icon,
    VoidCallback onTap, {
    Color iconColor = Colors.black87,
  }) {
    return Container(
      margin: const EdgeInsets.all(8),
      decoration: const BoxDecoration(
        color: Colors.white,
        shape: BoxShape.circle,
      ),
      child: IconButton(
        icon: Icon(icon, color: iconColor, size: 20),
        onPressed: onTap,
      ),
    );
  }
}
