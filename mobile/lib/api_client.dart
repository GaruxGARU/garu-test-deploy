import 'dart:convert';
import 'dart:async';
import 'dart:io';
import 'package:http/http.dart' as http;
import 'models.dart';

class ApiFailure implements Exception {
  final String message;
  final int? statusCode;
  const ApiFailure(this.message, [this.statusCode]);
  @override String toString() => message;
}

class FieldApi {
  final String baseUrl;
  String? token;

  FieldApi(this.baseUrl);

  Uri _uri(String path) => Uri.parse('${baseUrl.replaceFirst(RegExp(r'/$'), '')}$path');
  Map<String, String> get _headers => {
    'Content-Type': 'application/json',
    if (token != null) 'Authorization': 'Bearer $token',
  };

  dynamic _decode(http.Response response) {
    dynamic value;
    try { value = jsonDecode(response.body); }
    catch (_) { throw ApiFailure('Invalid API response', response.statusCode); }
    if (response.statusCode < 200 || response.statusCode >= 300) {
      final detail = value is Map ? value['detail'] : null;
      throw ApiFailure(detail is String ? detail : 'HTTP ${response.statusCode}', response.statusCode);
    }
    return value;
  }

  Future<String> login(String username, String password) async {
    final response = await http.post(_uri('/api/login'), headers: _headers,
      body: jsonEncode({'username': username, 'password': password})).timeout(const Duration(seconds: 15));
    final data = _decode(response) as Map<String, dynamic>;
    token = data['access_token'] as String;
    return (data['user'] as Map<String, dynamic>)['full_name'] as String;
  }

  Future<List<WorkOrder>> workOrders() async {
    final response = await http.get(_uri('/api/work-orders'), headers: _headers)
      .timeout(const Duration(seconds: 15));
    final records = _decode(response) as List<dynamic>;
    return records.map((e) => WorkOrder.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<void> updateStatus(int id, String status) async {
    final response = await http.patch(_uri('/api/work-orders/$id'), headers: _headers,
      body: jsonEncode({'status': status})).timeout(const Duration(seconds: 15));
    _decode(response);
  }

  Future<void> reportIncident(int id, String severity, String message) async {
    final response = await http.post(_uri('/api/work-orders/$id/incidents'), headers: _headers,
      body: jsonEncode({'severity': severity, 'message': message})).timeout(const Duration(seconds: 15));
    _decode(response);
  }

  static bool isNetworkFailure(Object error) => error is SocketException || error is http.ClientException || error is HandshakeException || error is TimeoutException;
}
