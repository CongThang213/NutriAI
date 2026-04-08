import 'package:flutter/material.dart';
import 'package:demo/models/recipe.dart';
import 'package:demo/services/api_service.dart';
import 'RecipeDetail_page.dart'; // Import màn hình chi tiết của bạn

class RecipeListPage extends StatefulWidget {
  const RecipeListPage({super.key});

  @override
  State<RecipeListPage> createState() => _RecipeListScreenState();
}

class _RecipeListScreenState extends State<RecipeListPage> {
  final ApiService _api = ApiService();
  List<Recipe> _recipes = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadRecipes();
  }

  Future<void> _loadRecipes() async {
    final results = await _api
        .getRecipes(); // Hàm này bạn đã viết trong ApiService
    setState(() {
      _recipes = results;
      _isLoading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Công thức nấu ăn")),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : ListView.builder(
              itemCount: _recipes.length,
              itemBuilder: (context, index) {
                final item = _recipes[index];
                return ListTile(
                  title: Text(item.nameVi),
                  subtitle: Text("${item.calories.round()} kcal"),
                  onTap: () {
                    // 💡 ĐÂY LÀ CHỖ TRUYỀN DỮ LIỆU:
                    // Khi bấm vào một món cụ thể, ta mới mở màn hình Chi tiết và truyền 'item' sang.
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => RecipeDetailPage(recipe: item),
                      ),
                    );
                  },
                );
              },
            ),
    );
  }
}
