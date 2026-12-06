import 'package:recipe_app/core/config/api_config.dart';
import 'package:recipe_app/models/user.dart';
import 'package:recipe_app/services/api/api_client.dart';
import 'package:recipe_app/services/auth_service.dart';

class ApiAuthService implements AuthService {
  ApiAuthService(this._client);

  final ApiClient _client;

  @override
  Future<User?> getCurrentUser() async {
    final token = await _client.getToken();
    if (token == null || token.isEmpty) {
      return null;
    }
    try {
      final json =
          await _client.get(ApiConfig.authCurrentUser) as Map<String, dynamic>;
      return User.fromJson(json);
    } on ApiException catch (e) {
      if (e.statusCode == 401) {
        await _client.clearToken();
        return null;
      }
      rethrow;
    }
  }

  @override
  Future<User> login({required String email, required String password}) async {
    final json =
        await _client.post(
              ApiConfig.authLogin,
              body: {'email': email, 'password': password},
              includeAuth: false,
            )
            as Map<String, dynamic>;

    final token = json['accessToken'] as String? ?? '';
    if (token.isNotEmpty) {
      await _client.saveToken(token);
    }
    return User.fromJson(json['user'] as Map<String, dynamic>);
  }

  @override
  Future<User> signUp({
    required String name,
    required String email,
    required String password,
  }) async {
    final json =
        await _client.post(
              ApiConfig.authSignUp,
              body: {'name': name, 'email': email, 'password': password},
              includeAuth: false,
            )
            as Map<String, dynamic>;

    final token = json['accessToken'] as String? ?? '';
    if (token.isNotEmpty) {
      await _client.saveToken(token);
    }
    return User.fromJson(json['user'] as Map<String, dynamic>);
  }

  @override
  Future<void> sendPasswordReset(String email) async {
    await _client.post(
      ApiConfig.authResetPassword,
      body: {'email': email},
      includeAuth: false,
    );
  }

  @override
  Future<User> signInWithGoogle() async {
    throw ApiException('Google Sign-In is not configured on the backend.');
  }

  @override
  Future<void> logout() async {
    await _client.clearToken();
  }
}
