import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:demo/models/user_draft.dart';
import 'package:demo/models/recipe.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:image_picker/image_picker.dart';

class ApiService {
  static final ApiService _instance = ApiService._internal();
  factory ApiService() => _instance;
  ApiService._internal() {
    _initDio();
  }

  String? _chatSessionId;

  String get mainBackendUrl {
    if (kIsWeb) return 'http://localhost:8000';
    if (defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:8000';
    }
    return 'http://localhost:8000';
  }

  String get aiBackendUrl {
    if (kIsWeb) return 'http://localhost:8001';
    if (defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:8001';
    }
    return 'http://localhost:8001';
  }

  late final Dio _dio;

  void _initDio() {
    _dio = Dio(
      BaseOptions(
        baseUrl: mainBackendUrl,
        connectTimeout: const Duration(seconds: 120),
        receiveTimeout: const Duration(seconds: 120),
        sendTimeout: const Duration(seconds: 120),
        validateStatus: (status) => status! < 500,
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json',
        },
      ),
    );

    // 💡 INTERCEPTOR HOẠT ĐỘNG HOÀN HẢO Ở ĐÂY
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
          debugPrint(
            "✅ Đăng ký & Đăng nhập thành công. Bắt đầu tạo Profile...",
          );
          // 1. Tạo Profile
          await updateProfile(
            height: draft.height,
            gender: draft.gender,
            dob: draft.dob ?? DateTime(2000, 1, 1),
            activityLevel: draft.activityLevel,
          );

          debugPrint("✅ Tạo Profile thành công. Bắt đầu tạo Goal...");
          // 2. Tạo Goal (Bây giờ nếu lỗi nó sẽ văng thẳng xuống phần catch bên dưới)
          String safeTargetDate =
              draft.targetDate ??
              DateTime.now()
                  .add(const Duration(days: 30))
                  .toIso8601String()
                  .split('T')[0];

          await createUserGoal(
            goalType: draft.goalType,
            targetWeight: draft.targetWeight,
            currentWeight: draft.currentWeight,
            dailyCalorieTarget: draft.dailyCalorieTarget ?? 2000,
            targetDate: safeTargetDate,
          );

          debugPrint("🎉 TẤT CẢ DATA ĐÃ LƯU THÀNH CÔNG VÀO DB!");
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
        // CẤT VÀO KÉT SẮT CHUẨN
        final prefs = await SharedPreferences.getInstance();
        await prefs.setString('access_token', response.data['access_token']);
        await prefs.setString('refresh_token', response.data['refresh_token']);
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
        '/api/v1/users/me/profile',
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

  // Trong api_service.dart
  Future<bool> createUserGoal({
    required String goalType,
    required double targetWeight,
    required double currentWeight,
    required int dailyCalorieTarget,
    required String targetDate,
  }) async {
    try {
      debugPrint(
        "Đang tạo Goal với data: type=$goalType, target=$targetWeight, date=$targetDate",
      );
      final response = await _dio.post(
        '/api/v1/users/me/goals',
        data: {
          'goal_type': goalType,
          'target_weight_kg': targetWeight.round(),
          'current_weight_kg': currentWeight.round(),
          'daily_calorie_target': dailyCalorieTarget,
          'target_date': targetDate,
        },
      );

      if (response.statusCode == 201 || response.statusCode == 200) {
        debugPrint("✅ Tạo Goal thành công!");
        return true;
      }

      // Nếu server trả về lỗi 400, 422 nhưng không văng vào catch
      debugPrint("❌ Tạo Goal thất bại với code: ${response.statusCode}");
      debugPrint("Chi tiết: ${response.data}");
      throw Exception("Lỗi server: ${response.data}");
    } on DioException catch (e) {
      // 💡 BẮT CHÍNH XÁC LỖI TỪ BACKEND ĐỂ FIX
      String errorMsg = "Lỗi kết nối";
      if (e.response != null) {
        if (e.response?.data is Map && e.response?.data['detail'] != null) {
          var detail = e.response?.data['detail'];
          if (detail is List) {
            errorMsg =
                "Sai định dạng ở trường: ${detail[0]['loc']} - ${detail[0]['msg']}";
          } else {
            errorMsg = detail.toString();
          }
        } else {
          errorMsg = e.response?.data.toString() ?? "Lỗi không xác định";
        }
      }
      debugPrint("🚨 DIO ERROR KHI TẠO GOAL: $errorMsg");
      throw Exception(errorMsg); // Ném thẳng ra ngoài cho Register bắt
    }
  }

  // Hàm quan trọng để các màn hình sau lấy dữ liệu
  Future<Map<String, dynamic>?> getActiveGoal() async {
    try {
      final response = await _dio.get('/api/v1/users/me/goals/active');
      if (response.statusCode == 200) return response.data;
      return null;
    } catch (e) {
      return null;
    }
  }

  // ================= TOKEN HELPERS =================

  Future<String?> _getValidAccessToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('access_token');
  }

  Future<String?> _refreshTokens() async {
    final prefs = await SharedPreferences.getInstance();
    final refreshToken = prefs.getString('refresh_token');
    if (refreshToken == null) return null;

    try {
      final response = await Dio(
        BaseOptions(baseUrl: mainBackendUrl),
      ).post('/auth/refresh', queryParameters: {'refresh_token': refreshToken});

      if (response.statusCode == 200) {
        final newAccess = response.data['access_token'];
        await prefs.setString('access_token', newAccess);
        return newAccess;
      }
    } catch (_) {}
    return null;
  }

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

      // 💡 CODE MỚI: Ép API khai ra lỗi thực sự
      String serverError = "Lỗi không xác định";
      if (response.data != null && response.data is Map) {
        serverError =
            response.data['detail']?.toString() ?? response.data.toString();
      }

      return {
        "success": false,
        "message": "Lỗi API (${response.statusCode}): $serverError",
      };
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
  // Hàm mới để lấy kế hoạch hiện tại của người dùng
  Future<List<dynamic>> getFoodLogsForDate(String mealDate) async {
    try {
      debugPrint("=== ĐANG LẤY FOOD LOGS CHO NGÀY: $mealDate ===");
      final response = await _dio.get(
        '/api/v1/food-logs/',
        queryParameters: {'meal_date': mealDate},
      );

      if (response.statusCode == 200) {
        final logs = response.data is List ? response.data : [];
        debugPrint("✅ LẤY ${logs.length} FOOD LOGS");
        return logs;
      }
      return [];
    } catch (e) {
      debugPrint("❌ LỖI GET FOOD LOGS: $e");
      return [];
    }
  }

  Future<Map<String, dynamic>> getActiveMealPlan() async {
    try {
      debugPrint("=== 1. ĐANG GỌI API LẤY DANH SÁCH KẾ HOẠCH ===");
      final response = await _dio.get(
        '/api/v1/meal-plans',
        queryParameters: {'active_only': true},
      );

      // Xử lý linh hoạt: Backend trả về List hay Map đều đọc được
      List planList = [];
      if (response.data is List) {
        planList = response.data;
      } else if (response.data is Map && response.data.containsKey('items')) {
        planList = response.data['items'];
      } else if (response.data is Map && response.data.containsKey('data')) {
        planList = response.data['data'];
      }

      if (planList.isNotEmpty) {
        String planId = planList[0]['plan_id'];
        debugPrint("=== 2. TÌM THẤY PLAN ID: $planId. ĐANG LẤY CHI TIẾT ===");

        final detailResponse = await _dio.get('/api/v1/meal-plans/$planId');
        return {"success": true, "data": detailResponse.data};
      }

      return {
        "success": false,
        "message":
            "Không tìm thấy kế hoạch nào. Server trả về: ${response.data}",
      };
    } catch (e) {
      debugPrint("=== LỖI GET ACTIVE MEAL PLAN: $e ===");
      if (e is DioException) {
        return {
          "success": false,
          "message": "Lỗi API: ${e.response?.statusCode} - ${e.response?.data}",
        };
      }
      return {"success": false, "message": e.toString()};
    }
  }

  Future<Map<String, dynamic>> searchFoods(String query) async {
    try {
      final resposne = await _dio.get(
        '/api/v1/foods/search',
        queryParameters: {'q': query, 'limit': 20},
      );
      if (resposne.statusCode == 200) {
        return {"success": true, "data": resposne.data['foods']};
      }
      return {"success": false, "message": "Lỗi API: ${resposne.statusCode}"};
    } catch (e) {
      return {"success": false, "message": "Lỗi kết nối: ${e.toString()}"};
    }
  }

  // ================= ANALYTICS =================
  Future<Map<String, dynamic>> getWeeklySummary() async {
    try {
      final response = await _dio.get('/api/v1/analytics/weekly-summary');
      if (response.statusCode == 200) {
        return {"success": true, "data": response.data};
      }
      return {"success": false, "message": "Lỗi lấy dữ liệu thống kê"};
    } on DioException catch (e) {
      String errorMsg = "Lỗi kết nối mạng";
      if (e.response != null) {
        errorMsg =
            "Lỗi Server (${e.response?.statusCode}): ${e.response?.data}";
        print("🚨 LỖI ANALYTICS: $errorMsg");
      }
      return {"success": false, "message": errorMsg};
    } catch (e) {
      return {"success": false, "message": "Lỗi ứng dụng: $e"};
    }
  }

  // ================= LẤY CHI TIẾT MÓN ĂN =================
  Future<Map<String, dynamic>> getFoodDetail(String foodId) async {
    try {
      final response = await _dio.get('/api/v1/foods/$foodId');
      if (response.statusCode == 200) {
        return {"success": true, "data": response.data};
      }
      return {"success": false, "message": "Không thể lấy chi tiết món ăn"};
    } catch (e) {
      return {"success": false, "message": "Lỗi kết nối: $e"};
    }
  }

  // ================= THÊM MÓN VÀO NHẬT KÝ =================
  Future<Map<String, dynamic>> logFood({
    String? foodId,
    String? servingId,
    required String mealType,
    required double quantity,
    required String mealDate,

    String? customName,
    double? customCalories,
    double? customProtein,
    double? customCarbs,
    double? customFat,
  }) async {
    try {
      final response = await _dio.post(
        '/api/v1/food-logs/', // Đảm bảo có dấu '/' ở cuối
        data: {
          if (foodId != null &&
              foodId.isNotEmpty &&
              foodId != 'placeholder-id-for-recipe')
            "food_id": foodId,
          if (servingId != null) "serving_id": servingId,
          "meal_type": mealType,
          "meal_date": mealDate,
          "quantity": quantity,
          "was_ai_recognized": false,

          if (customName != null) "food_name": customName,
          if (customCalories != null) "calories": customCalories,
          if (customProtein != null) "protein_g": customProtein,
          if (customCarbs != null) "carbs_g": customCarbs,
          if (customFat != null) "fat_g": customFat,
        },
      );

      if (response.statusCode == 200 || response.statusCode == 201) {
        return {"success": true, "data": response.data};
      }
      return {
        "success": false,
        "message": "Lỗi không xác định: ${response.statusCode}",
      };
    } on DioException catch (e) {
      // 💡 ĐÂY LÀ ĐOẠN QUAN TRỌNG NHẤT: Ép Flutter in ra lỗi thật của Backend
      String errorMsg = "Lỗi kết nối mạng";
      if (e.response != null) {
        // Trích xuất lỗi chi tiết từ FastAPI (Thường là lỗi 422)
        errorMsg =
            "Lỗi Server (${e.response?.statusCode}): ${e.response?.data}";
        print("🚨 CHI TIẾT LỖI TỪ BACKEND: $errorMsg");
      }
      return {"success": false, "message": errorMsg};
    } catch (e) {
      return {"success": false, "message": "Lỗi ứng dụng: $e"};
    }
  }

  Future<Map<String, dynamic>> getUserInfo() async {
    try {
      final response = await _dio.get('/api/v1/users/me');
      debugPrint("=== GET USER INFO RESPONSE: ${response.statusCode} ===");
      debugPrint("Data: ${response.data}");
      if (response.statusCode == 200)
        return {"success": true, "data": response.data};
      return {
        "success": false,
        "message": "Không thể lấy thông tin người dùng",
      };
    } catch (e) {
      debugPrint("=== ERROR GET USER INFO: $e ===");
      return {"success": false, "message": "Lỗi kết nối: $e"};
    }
  }

  Future<Map<String, dynamic>> getUserProfile() async {
    try {
      final response = await _dio.get('/api/v1/users/me/profile');
      debugPrint("=== GET USER PROFILE RESPONSE: ${response.statusCode} ===");
      debugPrint("Profile Data: ${response.data}");
      if (response.statusCode == 200)
        return {"success": true, "data": response.data};
      return {
        "success": false,
        "message": "Không thể lấy thông tin hồ sơ người dùng",
      };
    } catch (e) {
      debugPrint("=== ERROR GET USER PROFILE: $e ===");
      return {"success": false, "message": "Lỗi kết nối: $e"};
    }
  }

  Future<Map<String, dynamic>> askNutriAI(String question) async {
    try {
      final response = await _dio.post(
        '${aiBackendUrl}/api/v1/chat/ask',
        data: {
          'question': question,
          'session_id': _chatSessionId,
          'top_k': 3,
          'score_threshold': 0.35,
        },
        // 👇 THÊM ĐOẠN OPTIONS NÀY ĐỂ ÉP ĐỌC CHUẨN TIẾNG VIỆT (UTF-8)
        options: Options(
          headers: {
            "Accept": "application/json; charset=utf-8",
            "Content-Type": "application/json; charset=utf-8",
          },
          // Báo cho Dio biết kết quả trả về chắc chắn là JSON
          responseType: ResponseType.json,
        ),
      );

      if (response.statusCode == 200) {
        _chatSessionId = response.data['session_id'];
        return {"success": true, "answer": response.data['answer']};
      }
      return {"success": false, "message": "AI đang bận, vui lòng thử lại!"};
    } catch (e) {
      return {"success": false, "message": "Lỗi kết nối AI: $e"};
    }
  }

  // ================= ANALYTICS AI =================
  Future<Map<String, dynamic>> getWeeklyAiInsights() async {
    try {
      // 1. Lấy token thật từ Storage của bạn
      final token = await _getValidAccessToken();

      if (token == null || token.isEmpty) {
        return {'success': false, 'message': 'Vui lòng đăng nhập lại'};
      }

      // 2. Gọi sang cổng 8001 (aiBackendUrl) thay vì cổng chính 8000
      final response = await _dio.post(
        '$aiBackendUrl/api/v1/analytics/weekly-insights?language=vi',
        options: Options(
          headers: {"Authorization": "Bearer $token"},

          receiveTimeout: const Duration(seconds: 120),
          sendTimeout: const Duration(seconds: 120),
        ),
      );

      if (response.statusCode == 200) {
        return {'success': true, 'data': response.data};
      }
      return {
        'success': false,
        'message': 'Lỗi server (${response.statusCode})',
      };
    } catch (e) {
      print("🚨 LỖI GET WEEKLY AI INSIGHTS: $e");

      if (e is DioException) {
        if (e.response != null) {
          return {'success': false, 'message': 'Lỗi API: ${e.response?.data}'};
        }
        if (e.type == DioExceptionType.receiveTimeout) {
          return {
            'success': false,
            'message': 'AI đang bận phân tích, vui lòng thử lại sau.',
          };
        }
      }
      return {'success': false, 'message': 'Không thể kết nối tới AI'};
    }
  }

  // 1. Lấy danh sách công thức - Thêm xử lý an toàn
  Future<List<Recipe>> getRecipes({
    String? category,
    String? difficulty,
  }) async {
    try {
      final response = await _dio.get(
        '/api/v1/recipes',
        queryParameters: {
          if (category != null) 'category': category,
          if (difficulty != null) 'difficulty': difficulty,
        },
      );

      if (response.statusCode == 200) {
        final List data;
        if (response.data is List) {
          data = response.data;
        } else if (response.data is Map && response.data.containsKey('data')) {
          data = response.data['data'];
        } else {
          return [];
        }
        return data.map((e) => Recipe.fromJson(e)).toList();
      }
      return [];
    } catch (e) {
      debugPrint("🚨 Lỗi getRecipes: $e");
      return [];
    }
  }

  // 2. Lấy chi tiết món ăn

  Future<Recipe?> getRecipeDetail(String id) async {
    try {
      // 💡 KHÔNG CẦN CHÈN TOKEN THỦ CÔNG NỮA! Interceptor đã làm thay bạn.
      final response = await _dio.get('/api/v1/recipes/$id');

      if (response.statusCode == 200 && response.data != null) {
        return Recipe.fromJson(response.data);
      }
      return null;
    } catch (e) {
      debugPrint("🚨 Lỗi getRecipeDetail: $e");
      return null;
    }
  }

  // 3. TÍNH NĂNG XỊN: Tìm món theo thực phẩm có sẵn
  // Sửa lại theo đúng Schema MatchIngredientsResponse của Backend
  Future<Map<String, dynamic>> matchIngredients(List<String> foodIds) async {
    try {
      final response = await _dio.post(
        '/api/v1/recipes/match-ingredients',
        data: {'ingredient_ids': foodIds, 'min_match_score': 0.5, 'limit': 20},
      );

      if (response.statusCode == 200) {
        return {
          'success': true,
          'matches': response.data['matches'] ?? [],
          'total_count': response.data['total_count'] ?? 0,
        };
      }
      return {'success': false, 'message': 'Lỗi server'};
    } catch (e) {
      debugPrint("🚨 Lỗi matchIngredients: $e");
      return {'success': false, 'message': e.toString()};
    }
  }

  Future<Map<String, dynamic>> analyzeFoodImage(
    XFile image, {
    String? hint,
  }) async {
    try {
      final token = await _getValidAccessToken();
      if (token == null || token.isEmpty) {
        return {'success': false, 'message': 'Vui lòng đăng nhập lại'};
      }

      // Đọc ảnh thành dạng byte (Cách này chạy mượt trên cả Web và Điện thoại)
      final bytes = await image.readAsBytes();
      final multipartFile = MultipartFile.fromBytes(
        bytes,
        filename: image.name.isEmpty ? 'food_image.jpg' : image.name,
      );

      // Đóng gói thành Form-Data
      final formData = FormData.fromMap({
        'image': multipartFile,
        if (hint != null && hint.isNotEmpty) 'user_hint': hint,
      });

      // Bắn API lên Backend
      final response = await _dio.post(
        '$aiBackendUrl/api/v1/vision/analyze',
        data: formData,
        options: Options(
          headers: {"Authorization": "Bearer $token"},
          sendTimeout: const Duration(seconds: 60), // AI cần thời gian nhìn ảnh
          receiveTimeout: const Duration(seconds: 60),
        ),
      );

      if (response.statusCode == 200) {
        return {'success': true, 'data': response.data};
      }
      return {
        'success': false,
        'message': 'Lỗi server: ${response.statusCode}',
      };
    } catch (e) {
      if (e is DioException) {
        if (e.response?.statusCode == 429) {
          return {
            'success': false,
            'message': 'Hệ thống đang bận, vui lòng chờ 1 phút.',
          };
        }
        return {
          'success': false,
          'message': e.response?.data?['detail'] ?? 'Lỗi kết nối mạng.',
        };
      }
      return {'success': false, 'message': 'Lỗi: $e'};
    }
  }

  // Thêm vào ApiService
  Future<Map<String, dynamic>?> getMealTimingSuggestion() async {
    try {
      final response = await _dio.get('/api/v1/recommendations/meal-timing');
      if (response.statusCode == 200) {
        return response.data;
      }
      return null;
    } catch (e) {
      debugPrint("Lỗi lấy gợi ý bữa ăn: $e");
      return null;
    }
  }

  Future<Map<String, dynamic>?> getNextMealRecommendations(
    String mealType,
  ) async {
    try {
      final response = await _dio.get(
        '/api/v1/recommendations/next-meal',
        queryParameters: {'meal_type': mealType},
      );
      if (response.statusCode == 200) {
        return response.data;
      }
      return null;
    } catch (e) {
      debugPrint("Lỗi lấy danh sách món gợi ý: $e");
      return null;
    }
  }

  // ==========================================
  // API CHATBOT & NHẮC NHỞ (NUTRIAI CHEF)
  // ==========================================

  /// 1. Gửi tin nhắn cho AI và nhận câu trả lời
  Future<Map<String, dynamic>> sendChatMessage(
    String question, {
    String? sessionId,
  }) async {
    try {
      // Lưu ý: Đổi '/api/v1' thành prefix thực tế của Backend nếu cấu hình của bạn khác
      final response = await _dio.post(
        '/api/v1/chat/message',
        data: {
          "question": question,
          "top_k": 3,
          "score_threshold": 0.35,
          // Chỉ gửi session_id nếu đã có (để giữ ngữ cảnh cuộc trò chuyện)
          if (sessionId != null) "session_id": sessionId,
        },
      );

      // Backend của bạn trả về HTTP_201_CREATED cho endpoint này
      if (response.statusCode == 200 || response.statusCode == 201) {
        return {"success": true, "data": response.data};
      } else {
        return {
          "success": false,
          "message": "Lỗi từ server: ${response.statusCode}",
        };
      }
    } catch (e) {
      debugPrint("Lỗi gửi tin nhắn chat: $e");
      return {
        "success": false,
        "message": "Không thể kết nối đến AI Chef. Vui lòng thử lại!",
      };
    }
  }

  /// 2. Lấy lịch sử đoạn chat (Hỗ trợ phân trang)
  Future<Map<String, dynamic>> getChatHistory({
    int limit = 20,
    int offset = 0,
  }) async {
    try {
      final response = await _dio.get(
        '/api/v1/chat/history/paginated',
        queryParameters: {"limit": limit, "offset": offset},
      );

      if (response.statusCode == 200) {
        return {"success": true, "data": response.data};
      } else {
        return {"success": false, "message": "Không thể tải lịch sử chat."};
      }
    } catch (e) {
      debugPrint("Lỗi lấy lịch sử chat: $e");
      return {
        "success": false,
        "message": "Mất kết nối máy chủ khi tải lịch sử.",
      };
    }
  }

  /// 3. Lấy nhắc nhở/gợi ý thông minh (Dựa trên lịch sử uống nước, sức khỏe...)
  Future<Map<String, dynamic>> getChatReminders() async {
    try {
      // Backend của bạn định nghĩa prefix là /chat/reminder và route là /
      // Nên endpoint sẽ là /chat/reminder/
      final response = await _dio.get('/api/v1/chat/reminder/');

      if (response.statusCode == 200) {
        return {"success": true, "data": response.data};
      } else {
        return {"success": false, "message": "Không thể tải gợi ý."};
      }
    } catch (e) {
      debugPrint("Lỗi lấy nhắc nhở: $e");
      // Trả về false ngầm để UI bỏ qua phần nhắc nhở mà không làm crash app
      return {"success": false};
    }
  }

  /// Ghi nhận lượng nước uống
  Future<Map<String, dynamic>> logWater(int amountMl) async {
    try {
      final response = await _dio.post(
        '/api/v1/chat/water-log',
        data: {"amount_ml": amountMl},
      );
      if (response.statusCode == 200 || response.statusCode == 201) {
        return {"success": true, "data": response.data};
      }
      return {"success": false};
    } catch (e) {
      debugPrint("Lỗi ghi nước: $e");
      return {"success": false};
    }
  }

  /// Cập nhật tình trạng sức khỏe
  Future<Map<String, dynamic>> updateHealthStatus(String status) async {
    try {
      final response = await _dio.patch(
        '/api/v1/chat/health-status',
        data: {"health_status": status},
      );
      if (response.statusCode == 200) {
        return {"success": true, "data": response.data};
      }
      return {"success": false};
    } catch (e) {
      debugPrint("Lỗi cập nhật sức khỏe: $e");
      return {"success": false};
    }
  }

  // ==========================================
  // API USER MEMORY (TRÍ NHỚ AI)
  // ==========================================

  /// Lấy thông tin bộ nhớ AI hiện tại
  Future<Map<String, dynamic>> getUserMemory() async {
    try {
      final response = await _dio.get('/api/v1/chat/memory/');
      return {"success": true, "data": response.data};
    } catch (e) {
      return {"success": false, "message": "Không thể tải bộ nhớ AI."};
    }
  }

  /// Xuất (Export) dữ liệu bộ nhớ
  Future<Map<String, dynamic>> exportUserMemory() async {
    try {
      final response = await _dio.get('/api/v1/chat/memory/export');
      return {"success": true, "data": response.data};
    } catch (e) {
      return {"success": false, "message": "Lỗi khi xuất dữ liệu."};
    }
  }

  /// Nhập (Import) dữ liệu bộ nhớ
  Future<Map<String, dynamic>> importUserMemory(Map<String, dynamic> knowledge, String? notes) async {
    try {
      final response = await _dio.post(
        '/api/v1/chat/memory/import',
        data: {
          "knowledge": knowledge,
          "notes": notes,
        },
      );
      return {"success": true, "data": response.data};
    } catch (e) {
      return {"success": false, "message": "Lỗi khi nhập dữ liệu."};
    }
  }

  Future<void> logout() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('access_token');
    await prefs.remove('refresh_token');
  }
}
