import 'package:recipe_app/core/config/api_config.dart';
import 'package:recipe_app/models/recipe.dart';
import 'package:recipe_app/services/api/api_client.dart';
import 'package:recipe_app/services/recipe_service.dart';

class ApiRecipeService implements RecipeService {
  ApiRecipeService(this._client);

  final ApiClient _client;

  @override
  Future<List<Recipe>> getPopularRecipes() async {
    final list =
        await _client.get(ApiConfig.getPopularRecipes) as List<dynamic>;
    return list
        .map((item) => Recipe.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  @override
  Future<List<Recipe>> getRecommendedRecipes(List<String> ingredientIds) async {
    if (ingredientIds.isEmpty) {
      final list = await _client.get(ApiConfig.getRecipes) as List<dynamic>;
      return list
          .map((item) => Recipe.fromJson(item as Map<String, dynamic>))
          .toList();
    }

    final list =
        await _client.post(
              ApiConfig.getRecommendedRecipes,
              body: {'ingredientIds': ingredientIds},
            )
            as List<dynamic>;
    return list
        .map((item) => Recipe.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  @override
  Future<Recipe> getRecipeById(String id) async {
    final data = await _client.get(
      ApiConfig.getRecipeById(Uri.encodeComponent(id)),
    );
    if (data is! Map<String, dynamic>) {
      throw ApiException('Unexpected recipe response format.');
    }
    return Recipe.fromJson(data);
  }

  @override
  Future<List<Recipe>> getRecipesByIds(List<String> ids) async {
    if (ids.isEmpty) return const [];
    final idSet = ids.toSet();
    final list = await _client.get(ApiConfig.getRecipes) as List<dynamic>;
    return list
        .map((item) => Recipe.fromJson(item as Map<String, dynamic>))
        .where((recipe) => idSet.contains(recipe.id))
        .toList();
  }
}
