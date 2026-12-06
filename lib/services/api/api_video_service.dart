import 'package:recipe_app/core/config/api_config.dart';
import 'package:recipe_app/models/video.dart';
import 'package:recipe_app/services/api/api_client.dart';
import 'package:recipe_app/services/video_service.dart';

class ApiVideoService implements VideoService {
  ApiVideoService(this._client);

  final ApiClient _client;

  @override
  Future<Video?> getVideoForRecipe(String recipeId) async {
    try {
      final json =
          await _client.get(ApiConfig.getVideoByRecipeId(recipeId))
              as Map<String, dynamic>;
      return Video.fromJson(json);
    } on ApiException catch (e) {
      if (e.statusCode == 404) {
        return null;
      }
      rethrow;
    }
  }
}
