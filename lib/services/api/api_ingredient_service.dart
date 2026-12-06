import 'package:recipe_app/core/config/api_config.dart';
import 'package:recipe_app/models/ingredient.dart';
import 'package:recipe_app/services/api/api_client.dart';
import 'package:recipe_app/services/ingredient_service.dart';

class ApiIngredientService implements IngredientService {
  ApiIngredientService(this._client);

  final ApiClient _client;

  @override
  Future<List<Ingredient>> getIngredients() async {
    final list = await _client.get(ApiConfig.getIngredients) as List<dynamic>;
    return list
        .map((item) => Ingredient.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  @override
  Future<List<Ingredient>> searchIngredients(String query) async {
    final list =
        await _client.get(
              ApiConfig.searchIngredients,
              queryParameters: {'q': query},
            )
            as List<dynamic>;
    return list
        .map((item) => Ingredient.fromJson(item as Map<String, dynamic>))
        .toList();
  }
}
