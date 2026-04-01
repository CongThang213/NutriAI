import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:demo/models/user_draft.dart';
import 'storage.dart';

class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal() {
    _initDio();
  }

  String get baseUrl {
    if (kIsWeb) return 'http://localhost:8000';
    if (defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:8000';
    }
    return 'http://localhost:8000';
  }

  late final Dio _dio;
  final Storage _storage = Storage();

  void _initDio() {
    _dio = Dio(
      BaseOptions(
        baseUrl: baseUrl,
        connectTimeout: const Duration(seconds: 10),
        receiveTimeout: const Duration(seconds: 10),
        validateStatus: (status) => status! < 500,
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json',
        },
      ),
    );

    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await _getValidAccessToken();
          if (token != null && token.isNotEmpty) {
            options.headers['Authorization'] = 'Bearer ${token.trim()}';
          }
          return handler.next(options);
        },
        onError: (DioException e, handler) async {
          if (e.response?.statusCode == 401) {
            final refreshedToken = await _refreshTokens();
            if (refreshedToken != null) {
              final options = e.requestOptions;
              options.headers['Authorization'] = 'Bearer $refreshedToken';
              final response = await _dio.fetch(options);
              return handler.resolve(response);
            }
          }
          return handler.next(e);
        },
      ),
    );
  }

  // ================= AUTH SECTION =================

  Future<Map<String, dynamic>> registerWithDraft(
    String email,
    String password,
  ) async {
    final draft = UserDraft();
    try {
      final regRes = await _dio.post(
        '/auth/register',
        data: {
          "email": email,
          "password": password,
          "full_name": draft.fullName,
        },
      );

      if (regRes.statusCode == 201 || regRes.statusCode == 200) {
        final loginRes = await login(email, password);
        if (loginRes['success']) {
          await Future.wait([
            updateProfile(
              height: draft.height,
              gender: draft.gender,
              dob: draft.dob ?? DateTime(2000, 1, 1),
              activityLevel: draft.activityLevel,
            ),
            createUserGoal(
              goalType: draft.goalType,
              targetWeight: draft.targetWeight,
              currentWeight: draft.currentWeight,
            ),
          ]);
          return {"success": true, "message": "Thành công"};
        }
      }

      // Xử lý lỗi từ server trả về (4xx)
      String msg = "Đăng ký không thành công";
      if (regRes.data != null && regRes.data['detail'] != null) {
        var detail = regRes.data['detail'];
        msg = (detail is List)
            ? detail[0]['msg'].toString()
            : detail.toString();
      }
      return {"success": false, "message": msg};
    } catch (e) {
      // XỬ LÝ LỖI 503 HOẶC MẤT KẾT NỐI Ở ĐÂY
      String errorMsg = "Không thể kết nối đến máy chủ (Lỗi 503).";
      if (e is DioException) {
        if (e.response?.statusCode == 503) {
          errorMsg = "Server đang bảo trì hoặc chưa bật Database.";
        } else {
          errorMsg = e.message ?? "Lỗi kết nối mạng.";
        }
      }
      return {"success": false, "message": errorMsg};
    }
  }

  Future<Map<String, dynamic>> login(String email, String password) async {
    try {
      final response = await _dio.post(
        '/auth/login',
        data: {"email": email, "password": password},
      );
      if (response.statusCode == 200) {
        await _storage.write(
          key: 'access_token',
          value: response.data['access_token'],
        );
        await _storage.write(
          key: 'refresh_token',
          value: response.data['refresh_token'],
        );
        return {"success": true};
      }
      return {"success": false, "message": "Sai tài khoản"};
    } catch (e) {
      return {"success": false, "message": e.toString()};
    }
  }

  // ================= PROFILE & GOALS =================

  Future<bool> updateProfile({
    required double height,
    required String gender,
    required DateTime dob,
    required String activityLevel,
  }) async {
    try {
      final String formattedDate = dob.toIso8601String().split('T')[0];
      final response = await _dio.patch(
        '/users/me/profile',
        data: {
          'date_of_birth': formattedDate,
          'gender': gender,
          'height_cm': height.round(),
          'activity_level': activityLevel,
        },
      );
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  Future<bool> createUserGoal({
    required String goalType,
    required double targetWeight,
    required double currentWeight,
  }) async {
    try {
      final response = await _dio.post(
        '/users/me/goals',
        data: {
          'goal_type': goalType,
          'target_weight_kg': targetWeight.round(),
          'current_weight_kg': currentWeight.round(),
        },
      );
      return response.statusCode == 201;
    } catch (e) {
      return false;
    }
  }

  // Hàm quan trọng để các màn hình sau lấy dữ liệu
  Future<Map<String, dynamic>?> getActiveGoal() async {
    try {
      final response = await _dio.get('/users/me/goals/active');
      if (response.statusCode == 200) return response.data;
      return null;
    } catch (e) {
      return null;
    }
  }

  // ================= TOKEN HELPERS =================

  Future<String?> _getValidAccessToken() async {
    return await _storage.read(key: 'access_token');
  }

  Future<String?> _refreshTokens() async {
    final refreshToken = await _storage.read(key: 'refresh_token');
    if (refreshToken == null) return null;
    try {
      final response = await Dio(
        BaseOptions(baseUrl: baseUrl),
      ).post('/auth/refresh', queryParameters: {'refresh_token': refreshToken});
      if (response.statusCode == 200) {
        final newAccess = response.data['access_token'];
        await _storage.write(key: 'access_token', value: newAccess);
        return newAccess;
      }
    } catch (_) {}
    return null;
  }

  // ================= MEAL PLAN GENERATION =================
  // ================= MEAL PLAN GENERATION =================
  Future<Map<String, dynamic>> generateSmartMealPlan({
    required String planName,
    int days = 7,
    List<String>? tags,
    int? maxTime,
    double? budget,
    bool? useAvailableIngredients,
  }) async {
    try {
      final response = await _dio.post(
        '/api/v1/meal-plans/generate',
        data: {
          // 👈 Gửi qua Body (data)
          'plan_name': planName,
          'days': days,
          'preferences': {
            if (tags != null && tags.isNotEmpty) 'tags': tags,
            if (maxTime != null) 'max_cook_time': maxTime,
            if (budget != null) 'budget': budget,
            if (useAvailableIngredients != null)
              'use_available_ingredients': useAvailableIngredients,
          },
        },
      );

      if (response.statusCode == 201 || response.statusCode == 200) {
        return {"success": true, "data": response.data};
      }
      return {"success": false, "message": "Lỗi không xác định"};
    } catch (e) {
      String errorMessage = "Lỗi kết nối";
      if (e is DioException && e.response?.data != null) {
        var detail = e.response?.data['detail'];
        if (detail is List) {
          // 💡 CẢI TIẾN: In ra tên của cái trường bị thiếu để biết đường mà sửa!
          errorMessage =
              "Thiếu/Sai dữ liệu ở: ${detail[0]['loc']} - ${detail[0]['msg']}";
        } else {
          errorMessage = detail.toString();
        }
      }
      return {"success": false, "message": errorMessage};
    }
  }

  // Hàm mới để lấy kế hoạch hiện tại của người dùng
  Future<Map<String, dynamic>> getActiveMealPlan() async {
    try {
      // Gọi route GET /meal-plans?active_only=true
      final response = await _dio.get(
        '/meal-plans',
        queryParameters: {'active_only': true},
      );
      if (response.data is List && (response.data as List).isNotEmpty) {
        // Lấy cái đầu tiên làm kế hoạch hiện tại
        return {"success": true, "data": response.data[0]};
      }
      return {"success": false, "message": "Chưa có kế hoạch nào"};
    } catch (e) {
      return {"success": false, "message": e.toString()};
    }
  }

  Future<void> logout() async {
    await _storage.deleteAll();
  }
}
