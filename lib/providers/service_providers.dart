import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:recipe_app/services/api/api_auth_service.dart';
import 'package:recipe_app/services/api/api_client.dart';
import 'package:recipe_app/services/api/api_ingredient_service.dart';
import 'package:recipe_app/services/api/api_recipe_service.dart';
import 'package:recipe_app/services/api/api_video_service.dart';
import 'package:recipe_app/services/auth_service.dart';
import 'package:recipe_app/services/ingredient_service.dart';
import 'package:recipe_app/services/recipe_service.dart';
import 'package:recipe_app/services/video_service.dart';

final apiClientProvider = Provider<ApiClient>((ref) {
  return ApiClient();
});

final authServiceProvider = Provider<AuthService>((ref) {
  return ApiAuthService(ref.watch(apiClientProvider));
});

final ingredientServiceProvider = Provider<IngredientService>((ref) {
  return ApiIngredientService(ref.watch(apiClientProvider));
});

final recipeServiceProvider = Provider<RecipeService>((ref) {
  return ApiRecipeService(ref.watch(apiClientProvider));
});

final videoServiceProvider = Provider<VideoService>((ref) {
  return ApiVideoService(ref.watch(apiClientProvider));
});
