import 'package:recipe_app/models/cooking_step.dart';
import 'package:recipe_app/models/recipe_ingredient.dart';

class Recipe {
  const Recipe({
    required this.id,
    required this.title,
    required this.description,
    required this.category,
    required this.cookTimeMinutes,
    required this.servings,
    required this.difficulty,
    required this.ingredients,
    required this.steps,
    this.dietType = 'veg',
    this.ageGroup = 'all',
    this.videoId,
    this.imageUrl,
  });

  final String id;
  final String title;
  final String description;
  final String category;
  final int cookTimeMinutes;
  final int servings;
  final String difficulty;
  final String dietType;
  final String ageGroup;
  final List<RecipeIngredient> ingredients;
  final List<CookingStep> steps;
  final String? videoId;
  final String? imageUrl;

  factory Recipe.fromJson(Map<String, dynamic> json) {
    final rawIngredients = json['ingredients'] as List<dynamic>? ?? const [];
    final rawSteps = json['steps'] as List<dynamic>? ?? const [];

    return Recipe(
      id: json['id']?.toString() ?? '',
      title: json['title']?.toString() ?? 'Untitled Recipe',
      description: json['description']?.toString() ?? '',
      category: json['category']?.toString() ?? 'General',
      cookTimeMinutes: (json['cookTimeMinutes'] as num?)?.toInt() ?? 0,
      servings: (json['servings'] as num?)?.toInt() ?? 1,
      difficulty: json['difficulty']?.toString() ?? 'Easy',
      dietType: json['dietType']?.toString() ?? 'veg',
      ageGroup: json['ageGroup']?.toString() ?? 'all',
      ingredients: rawIngredients
          .whereType<Map<String, dynamic>>()
          .map(RecipeIngredient.fromJson)
          .toList(),
      steps: rawSteps
          .whereType<Map<String, dynamic>>()
          .map(CookingStep.fromJson)
          .toList(),
      videoId: json['videoId']?.toString(),
      imageUrl: json['imageUrl']?.toString(),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'description': description,
      'category': category,
      'cookTimeMinutes': cookTimeMinutes,
      'servings': servings,
      'difficulty': difficulty,
      'dietType': dietType,
      'ageGroup': ageGroup,
      'ingredients': ingredients.map((item) => item.toJson()).toList(),
      'steps': steps.map((item) => item.toJson()).toList(),
      'videoId': videoId,
      'imageUrl': imageUrl,
    };
  }

  RecipeMatchInfo getMatchInfo(Set<String> selectedIds) {
    final matched = <RecipeIngredient>[];
    final missing = <RecipeIngredient>[];

    for (final item in ingredients) {
      final isSelected =
          selectedIds.contains(item.ingredientId) ||
          selectedIds.any((id) {
            final cleanId = id.toLowerCase().replaceAll(
              RegExp(r'^(ing-|custom-)'),
              '',
            );
            final cleanItemId = item.ingredientId.toLowerCase().replaceAll(
              'ing-',
              '',
            );
            final cleanName = item.name.toLowerCase();
            return cleanId == cleanItemId ||
                cleanId == cleanName ||
                cleanName.contains(cleanId);
          });

      if (isSelected) {
        matched.add(item);
      } else {
        missing.add(item);
      }
    }

    return RecipeMatchInfo(
      matchedCount: matched.length,
      totalCount: ingredients.length,
      matchedIngredients: matched,
      missingIngredients: missing,
    );
  }
}

class RecipeMatchInfo {
  const RecipeMatchInfo({
    required this.matchedCount,
    required this.totalCount,
    required this.matchedIngredients,
    required this.missingIngredients,
  });

  final int matchedCount;
  final int totalCount;
  final List<RecipeIngredient> matchedIngredients;
  final List<RecipeIngredient> missingIngredients;

  bool get isComplete => matchedCount == totalCount && totalCount > 0;
  bool get hasMatch => matchedCount > 0;
  bool get hasMissing => missingIngredients.isNotEmpty;
}
