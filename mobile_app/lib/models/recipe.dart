class Recipe {
  final String recipeId;
  final String nameVi;
  final String? description;
  final String category;
  final int? prepTime;
  final int? cookTime;
  final int servings;
  final String difficulty;
  final String? imageUrl;
  final List<String> tags;

  // Thông số dinh dưỡng
  final double calories;
  final double protein;
  final double carbs;
  final double fat;

  // Dữ liệu chi tiết (Có thể null khi ở màn hình danh sách)
  final List<RecipeIngredient>? ingredients;
  final List<dynamic>? instructionSteps;
  final bool isFavorited;

  Recipe({
    required this.recipeId,
    required this.nameVi,
    this.description,
    required this.category,
    this.prepTime,
    this.cookTime,
    required this.servings,
    required this.difficulty,
    this.imageUrl,
    required this.tags,
    required this.calories,
    required this.protein,
    required this.carbs,
    required this.fat,
    this.ingredients,
    this.instructionSteps,
    this.isFavorited = false,
  });

  factory Recipe.fromJson(Map<String, dynamic> json) {
    return Recipe(
      recipeId: json['recipe_id'],
      nameVi: json['name_vi'],
      description: json['description'],
      category: json['category'],
      prepTime: json['prep_time_minutes'],
      cookTime: json['cook_time_minutes'],
      servings: json['servings'] ?? 1,
      difficulty: json['difficulty_level'] ?? 'medium',
      imageUrl: json['image_url'],
      tags: List<String>.from(json['tags'] ?? []),
      calories:
          double.tryParse(json['calories_per_serving']?.toString() ?? '0') ?? 0,
      protein:
          double.tryParse(json['protein_per_serving']?.toString() ?? '0') ?? 0,
      carbs: double.tryParse(json['carbs_per_serving']?.toString() ?? '0') ?? 0,
      fat: double.tryParse(json['fat_per_serving']?.toString() ?? '0') ?? 0,
      isFavorited: json['is_favorited'] ?? false,
      ingredients: json['ingredients'] != null
          ? (json['ingredients'] as List)
                .map((i) => RecipeIngredient.fromJson(i))
                .toList()
          : null,
      instructionSteps: json['instructions_steps'],
    );
  }
}

class RecipeIngredient {
  final String name;
  final double quantity;
  final String unit;
  final String? notes;

  RecipeIngredient({
    required this.name,
    required this.quantity,
    required this.unit,
    this.notes,
  });

  factory RecipeIngredient.fromJson(Map<String, dynamic> json) =>
      RecipeIngredient(
        name: json['ingredient_name'],
        quantity: double.tryParse(json['quantity'].toString()) ?? 0,
        unit: json['unit'],
        notes: json['notes'],
      );
}
