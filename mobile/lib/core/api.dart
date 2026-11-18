import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import 'config.dart';

/// Tokens live only in Android Keystore-backed secure storage. Never logged.
class TokenStore {
  TokenStore([FlutterSecureStorage? s]) : _s = s ?? const FlutterSecureStorage(aOptions: AndroidOptions(encryptedSharedPreferences: true));
  final FlutterSecureStorage _s;
  Future<String?> access() => _s.read(key: 'access');
  Future<String?> refresh() => _s.read(key: 'refresh');
  Future<void> save(Map<String, dynamic> bundle) async {
    await _s.write(key: 'access', value: bundle['access_token'] as String);
    await _s.write(key: 'refresh', value: bundle['refresh_token'] as String);
  }

  Future<void> clear() => _s.deleteAll();
}

class ApiError implements Exception {
  ApiError(this.code, [this.status]);
  final String code;
  final int? status;
  bool get coldStart => status == null || status == 502 || status == 503 || status == 504;
  @override
  String toString() => 'ApiError($code, $status)';
}

/// Envelope client: {ok, data, error, ts}. Adds the bearer token and refreshes it once on 401.
class Api {
  Api(this.tokens, {Dio? dio})
      : _dio = dio ??
            Dio(BaseOptions(
              baseUrl: AppConfig.baseUrl + AppConfig.apiPrefix,
              connectTimeout: const Duration(seconds: 20),
              receiveTimeout: const Duration(seconds: 40),
              validateStatus: (_) => true,
            ));
  final TokenStore tokens;
  final Dio _dio;

  Future<Map<String, dynamic>> _call(String method, String path, {Map<String, dynamic>? body, bool auth = true, bool retried = false}) async {
    final headers = <String, String>{};
    if (auth) {
      final a = await tokens.access();
      if (a != null) headers['Authorization'] = 'Bearer $a';
    }
    Response<dynamic> r;
    try {
      r = await _dio.request<dynamic>(path, data: body, options: Options(method: method, headers: headers));
    } on DioException {
      throw ApiError('network');
    }
    final status = r.statusCode ?? 0;
    if (status == 401 && auth && !retried && await _refresh()) {
      return _call(method, path, body: body, auth: auth, retried: true);
    }
    final j = r.data;
    if (j is Map<String, dynamic> && j['ok'] == true) {
      return (j['data'] as Map<String, dynamic>?) ?? <String, dynamic>{};
    }
    throw ApiError(j is Map<String, dynamic> ? (j['error'] as String? ?? 'error') : 'http_$status', status);
  }

  Future<bool> _refresh() async {
    final rt = await tokens.refresh();
    if (rt == null) return false;
    try {
      final d = await _call('POST', '/token/refresh', body: {'refresh_token': rt}, auth: false, retried: true);
      await tokens.save(d);
      return true;
    } catch (_) {
      return false;
    }
  }

  Future<void> pair(String code, String deviceName) async {
    final d = await _call('POST', '/pair', body: {'code': code, 'device_name': deviceName}, auth: false);
    await tokens.save(d);
  }

  Future<Map<String, dynamic>> get(String path) => _call('GET', path);
  Future<Map<String, dynamic>> meta() => _call('GET', '/meta', auth: false);

  /// Render free tier cold start: retry /meta until it answers or ~90 s pass.
  Future<Map<String, dynamic>> wake({void Function(int seconds)? onTick}) async {
    final sw = Stopwatch()..start();
    while (true) {
      try {
        return await meta();
      } on ApiError catch (e) {
        if (!e.coldStart || sw.elapsed.inSeconds >= AppConfig.coldStartMaxSeconds) rethrow;
        onTick?.call(sw.elapsed.inSeconds);
        await Future<void>.delayed(const Duration(seconds: 5));
      }
    }
  }
}
