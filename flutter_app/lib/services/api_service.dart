import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import '../config/app_config.dart';
import '../models/models.dart';

/// Centralized API service with JWT authentication
class ApiService {
  static const _storage = FlutterSecureStorage();

  static Future<Map<String, String>> _headers({bool auth = true}) async {
    final headers = {'Content-Type': 'application/json'};
    if (auth) {
      final token = await _storage.read(key: AppConfig.tokenKey);
      if (token != null) headers['Authorization'] = 'Bearer $token';
    }
    return headers;
  }

  // ──── Auth ────
  static Future<Map<String, dynamic>> register(Map<String, dynamic> data) async {
    final res = await http.post(
      Uri.parse('${AppConfig.baseUrl}/auth/register/'),
      headers: await _headers(auth: false),
      body: jsonEncode(data),
    );
    return _handleResponse(res);
  }

  static Future<Map<String, dynamic>> login(String username, String password) async {
    final res = await http.post(
      Uri.parse('${AppConfig.baseUrl}/auth/login/'),
      headers: await _headers(auth: false),
      body: jsonEncode({'username': username, 'password': password}),
    );
    final data = _handleResponse(res);
    if (data.containsKey('access')) {
      await _storage.write(key: AppConfig.tokenKey, value: data['access']);
      await _storage.write(key: AppConfig.refreshKey, value: data['refresh']);
    }
    return data;
  }

  static Future<void> logout() async {
    await _storage.delete(key: AppConfig.tokenKey);
    await _storage.delete(key: AppConfig.refreshKey);
  }

  static Future<Map<String, dynamic>> getProfile() => _get('/auth/profile/');

  static Future<Map<String, dynamic>> updateProfile(Map<String, dynamic> data) =>
      _put('/auth/profile/update/', data);

  static Future<Map<String, dynamic>> changePassword(Map<String, dynamic> data) =>
      _post('/auth/change-password/', data);

  // ──── Approval ────
  static Future<Map<String, dynamic>> getApprovalStatus() =>
      _get('/auth/approval-status/');

  static Future<Map<String, dynamic>> getPendingStudents() =>
      _get('/approval/pending-students/');

  static Future<Map<String, dynamic>> approveStudent(int id, {String action = 'approve'}) =>
      _post('/approval/approve-student/$id/', {'action': action});

  // ──── Cities & Schools ────
  static Future<List<City>> getCities() async {
    final data = await _getList('/cities/');
    final list = data is List ? data : (data['results'] as List? ?? []);
    return list.map((e) => City.fromJson(e)).toList();
  }

  static Future<List<School>> getSchools({int? cityId}) async {
    final params = cityId != null ? {'city': '$cityId'} : null;
    final data = await _getList('/schools/', params: params);
    final list = data is List ? data : (data['results'] as List? ?? []);
    return list.map((e) => School.fromJson(e)).toList();
  }

  // ──── Dashboard ────
  static Future<Map<String, dynamic>> getDashboard() => _get('/dashboard/');

  // ──── Exam Year Browsing (main navigation flow) ────
  /// Get all available GC exam years with subject counts
  static Future<List<ExamYear>> getExamYears() async {
    final data = await _getList('/exam-years/');
    final list = data is List ? data : (data['results'] as List? ?? []);
    return list.map((e) => ExamYear.fromJson(e)).toList();
  }

  /// Get subjects and exams for a specific GC exam year
  static Future<Map<String, dynamic>> getExamYearSubjects(int examYear) =>
      _get('/exam-years/$examYear/subjects/');

  // ──── Subjects ────
  static Future<Map<String, dynamic>> getSubjects({Map<String, String>? params}) =>
      _get('/subjects/', params: params);

  // ──── Questions ────
  static Future<Map<String, dynamic>> getQuestions({Map<String, String>? params}) =>
      _get('/questions/', params: params);

  // ──── Exams ────
  static Future<Map<String, dynamic>> getExams({Map<String, String>? params}) =>
      _get('/exams/', params: params);

  static Future<Map<String, dynamic>> getExamDetail(int id) => _get('/exams/$id/');
  static Future<Map<String, dynamic>> startExam(int id) => _get('/exams/$id/start/');

  static Future<Map<String, dynamic>> submitExam(int id, Map<String, dynamic> data) =>
      _post('/exams/$id/submit/', data);

  // ──── Results ────
  static Future<Map<String, dynamic>> getResults({Map<String, String>? params}) =>
      _get('/results/', params: params);

  static Future<Map<String, dynamic>> getResultDetail(int id) => _get('/results/$id/');
  static Future<Map<String, dynamic>> getAnalytics() => _get('/results/analytics/');

  // ──── Rankings ────
  static Future<Map<String, dynamic>> getNationalRanking({int? page}) =>
      _get('/rankings/national/', params: page != null ? {'page': '$page'} : null);

  static Future<Map<String, dynamic>> getSchoolRanking({int? schoolId}) =>
      _get('/rankings/school/', params: schoolId != null ? {'school': '$schoolId'} : null);

  static Future<Map<String, dynamic>> getCityRanking({int? cityId}) =>
      _get('/rankings/city/', params: cityId != null ? {'city': '$cityId'} : null);

  static Future<dynamic> getLeaderboard() => _getList('/rankings/leaderboard/');

  // ──── Universities & Scholarships ────
  static Future<Map<String, dynamic>> getUniversities({Map<String, String>? params}) =>
      _get('/universities/', params: params);

  static Future<Map<String, dynamic>> getScholarships({Map<String, String>? params}) =>
      _get('/scholarships/', params: params);

  static Future<Map<String, dynamic>> applyToUniversity(Map<String, dynamic> data) =>
      _post('/applications/', data);

  // ──── Notifications ────
  static Future<Map<String, dynamic>> getNotifications({Map<String, String>? params}) =>
      _get('/notifications/', params: params);

  static Future<Map<String, dynamic>> markNotificationRead(int id) =>
      _post('/notifications/$id/mark-read/', {});

  static Future<Map<String, dynamic>> markAllNotificationsRead() =>
      _post('/notifications/mark-all-read/', {});

  // ──── AI Recommendations ────
  static Future<Map<String, dynamic>> getRecommendations() => _get('/ai/recommendations/');

  // ──── Internal helpers ────
  static Future<Map<String, dynamic>> _get(String path, {Map<String, String>? params}) async {
    final uri = Uri.parse('${AppConfig.baseUrl}$path').replace(queryParameters: params);
    final res = await http.get(uri, headers: await _headers());
    return _handleResponse(res);
  }

  static Future<Map<String, dynamic>> _post(String path, Map<String, dynamic> data) async {
    final res = await http.post(
      Uri.parse('${AppConfig.baseUrl}$path'),
      headers: await _headers(),
      body: jsonEncode(data),
    );
    return _handleResponse(res);
  }

  static Future<Map<String, dynamic>> _put(String path, Map<String, dynamic> data) async {
    final res = await http.put(
      Uri.parse('${AppConfig.baseUrl}$path'),
      headers: await _headers(),
      body: jsonEncode(data),
    );
    return _handleResponse(res);
  }

  static Future<dynamic> _getList(String path, {Map<String, String>? params}) async {
    final uri = Uri.parse('${AppConfig.baseUrl}$path').replace(queryParameters: params);
    final res = await http.get(uri, headers: await _headers());
    if (res.statusCode == 200) {
      if (res.body.isEmpty) return <String>[];
      try { return jsonDecode(res.body); }
      catch (_) { throw Exception('Invalid JSON: ${res.body}'); }
    }
    throw ApiException(res.statusCode, res.body);
  }

  static Map<String, dynamic> _handleResponse(http.Response res) {
    final body = res.body;
    if (body.isEmpty) return {'status': res.statusCode};
    dynamic data;
    try { data = jsonDecode(body); }
    catch (_) { return {'raw': body, 'status': res.statusCode}; }
    if (res.statusCode >= 200 && res.statusCode < 300) {
      if (data is Map<String, dynamic>) return data;
      if (data is List) return {'results': data};
      return {'data': data};
    }
    throw ApiException(res.statusCode, data);
  }

  static Future<bool> isLoggedIn() async {
    final token = await _storage.read(key: AppConfig.tokenKey);
    return token != null;
  }
}

class ApiException implements Exception {
  final int statusCode;
  final dynamic data;
  ApiException(this.statusCode, this.data);
  @override
  String toString() => 'ApiException($statusCode): $data';
}
