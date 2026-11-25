import 'dart:async';
import 'dart:convert';

import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import 'cache.dart';
import 'config.dart';
import 'errors.dart';

/// Tokens live only in Android Keystore-backed secure storage. Never logged, never cached elsewhere.
abstract class TokenStore {
  Future<String?> access();
  Future<String?> refresh();
  Future<void> save(Map<String, dynamic> bundle);
  Future<String?> pairedAt();
  Future<void> clear();
}

class SecureTokenStore implements TokenStore {
  SecureTokenStore([FlutterSecureStorage? s]) : _s = s ?? const FlutterSecureStorage(aOptions: AndroidOptions(encryptedSharedPreferences: true));
  final FlutterSecureStorage _s;
  @override
  Future<String?> access() => _s.read(key: 'access');
  @override
  Future<String?> refresh() => _s.read(key: 'refresh');
  @override
  Future<String?> pairedAt() => _s.read(key: 'paired_at');
  @override
  Future<void> save(Map<String, dynamic> bundle) async {
    await _s.write(key: 'access', value: bundle['access_token'] as String);
    await _s.write(key: 'refresh', value: bundle['refresh_token'] as String);
    if (bundle['issued_at'] != null && await pairedAt() == null) await _s.write(key: 'paired_at', value: bundle['issued_at'] as String);
  }

  @override
  Future<void> clear() => _s.deleteAll();
}

/// Adds the bearer token to every request that needs one.
class AuthInterceptor extends Interceptor {
  AuthInterceptor(this.tokens);
  final TokenStore tokens;
  @override
  Future<void> onRequest(RequestOptions options, RequestInterceptorHandler handler) async {
    final o = options, h = handler;
    if (o.extra['auth'] != false) {
      // P5-CI: a phone whose secure storage does not answer must not freeze every request (2 s, then the request goes without a token)
      String? a;
      try {
        a = await tokens.access().timeout(const Duration(seconds: 2));
      } catch (_) {
        a = null;
      }
      if (a != null) o.headers['Authorization'] = 'Bearer $a';
    }
    h.next(o);
  }
}

/// Retries GETs on network errors and 502/503/504 (Render cold start) with backoff 1 s, 2 s, 4 s.
class RetryInterceptor extends Interceptor {
  RetryInterceptor(this.dio, {this.retries = 3, this.sleep = _defaultSleep});
  final Dio dio;
  final int retries;
  final Future<void> Function(Duration) sleep;
  static Future<void> _defaultSleep(Duration d) => Future<void>.delayed(d);

  static bool _retryableStatus(int? s) => s == 502 || s == 503 || s == 504;

  @override
  Future<void> onError(DioException err, ErrorInterceptorHandler handler) async {
    final e = err, h = handler;
    final o = e.requestOptions;
    final n = (o.extra['retry'] as int?) ?? 0;
    if (o.extra['noRetry'] != true && o.method == 'GET' && n < retries && (e.response == null || _retryableStatus(e.response?.statusCode))) {
      await sleep(Duration(seconds: 1 << n));
      o.extra['retry'] = n + 1;
      try {
        return h.resolve(await dio.fetch<dynamic>(o));
      } on DioException catch (e2) {
        return h.next(e2);
      }
    }
    h.next(e);
  }

  @override
  Future<void> onResponse(Response<dynamic> response, ResponseInterceptorHandler handler) async {
    final r = response, h = handler;
    final o = r.requestOptions;
    final n = (o.extra['retry'] as int?) ?? 0;
    if (o.extra['noRetry'] != true && o.method == 'GET' && n < retries && _retryableStatus(r.statusCode)) {
      await sleep(Duration(seconds: 1 << n));
      o.extra['retry'] = n + 1;
      try {
        return h.resolve(await dio.fetch<dynamic>(o));
      } on DioException catch (e2) {
        return h.reject(e2);
      }
    }
    h.next(r);
  }
}

/// A loaded payload plus where it came from (network or offline cache) and when it was fetched.
class Loaded<T> {
  const Loaded(this.data, this.fetchedAt, {this.fromCache = false, this.offline = false});
  final T data;
  final DateTime fetchedAt;
  final bool fromCache;
  final bool offline;
  bool get stale => offline || DateTime.now().toUtc().difference(fetchedAt).inMinutes > 15;
  Loaded<R> map<R>(R Function(T) f) => Loaded(f(data), fetchedAt, fromCache: fromCache, offline: offline);
}

Map<String, dynamic> _decode(String body) => jsonDecode(body) as Map<String, dynamic>;

/// Big answers (School is ~100 KB) are parsed off the UI thread.
Future<Map<String, dynamic>> decodeJson(String body) => body.length > 50000 ? compute(_decode, body) : Future.value(_decode(body));

/// Envelope client: {ok, data, error, ts}. ETag/304 against the offline cache, refresh-once on 401.
class Api {
  Api(this.tokens, this.cache, {Dio? dio, this.onUnpaired, Future<void> Function(Duration)? retrySleep})
      : _dio = dio ??
            Dio(BaseOptions(
              baseUrl: AppConfig.baseUrl + AppConfig.apiPrefix,
              connectTimeout: const Duration(seconds: 8),
              sendTimeout: const Duration(seconds: 20),
              receiveTimeout: const Duration(seconds: 45),
              validateStatus: (_) => true,
              responseType: ResponseType.plain,
            )) {
    _dio.interceptors.addAll([AuthInterceptor(tokens), RetryInterceptor(_dio, sleep: retrySleep ?? RetryInterceptor._defaultSleep)]);
  }
  final TokenStore tokens;
  final ApiCache cache;
  final Dio _dio;
  void Function()? onUnpaired;
  Future<bool>? _refreshing;

  /// [timeout] (startup calls: 8 s) caps the whole request, connect + answer; [retry] false switches the automatic retries off.
  Future<Response<dynamic>> _send(String method, String path,
      {Object? body, bool auth = true, Map<String, String>? headers, Duration? timeout, bool retry = true}) async {
    try {
      final call = _dio.request<dynamic>(path,
          data: body,
          options: Options(
            method: method,
            headers: headers,
            extra: {'auth': auth, if (!retry) 'noRetry': true},
            sendTimeout: timeout,
            receiveTimeout: timeout,
          ));
      return await (timeout == null ? call : call.timeout(timeout));
    } on DioException {
      throw const AppError(ErrorKind.network, 0);
    } on TimeoutException {
      throw const AppError(ErrorKind.network, 0);
    }
  }

  Future<bool> _refreshOnce() {
    return _refreshing ??= () async {
      try {
        final rt = await tokens.refresh();
        if (rt == null) return false;
        final r = await _send('POST', '/token/refresh', body: {'refresh_token': rt}, auth: false);
        final j = _decode(r.data as String);
        if (r.statusCode == 200 && j['ok'] == true) {
          await tokens.save(j['data'] as Map<String, dynamic>);
          return true;
        }
        return false;
      } catch (_) {
        return false;
      } finally {
        _refreshing = null;
      }
    }();
  }

  Future<Loaded<Map<String, dynamic>>> _fromCache(CacheEntry c, {required bool offline}) async =>
      Loaded((await decodeJson(c.body))['data'] as Map<String, dynamic>, c.fetchedAt, fromCache: true, offline: offline);

  /// GET with offline cache. Returns fresh data, a 304-confirmed cached copy, or (when offline) the cached copy marked offline.
  Future<Loaded<Map<String, dynamic>>> get(String path, {bool auth = true, Duration? timeout}) async {
    final cached = cache.get(path);
    Response<dynamic> r;
    try {
      r = await _send('GET', path,
          auth: auth, headers: cached?.etag != null ? {'If-None-Match': cached!.etag!} : null, timeout: timeout, retry: timeout == null);
      if (r.statusCode == 401 && auth) {
        if (await _refreshOnce()) {
          r = await _send('GET', path, auth: auth, timeout: timeout, retry: timeout == null);
        } else {
          onUnpaired?.call();
          throw const AppError(ErrorKind.auth, 401);
        }
      }
    } on AppError catch (e) {
      if (cached != null && e.kind == ErrorKind.network) return _fromCache(cached, offline: true);
      rethrow;
    }
    final now = DateTime.now().toUtc();
    if (r.statusCode == 304 && cached != null) {
      await cache.touch(path, now);
      return Loaded((await decodeJson(cached.body))['data'] as Map<String, dynamic>, now, fromCache: true);
    }
    final text = (r.data as String?) ?? '';
    Map<String, dynamic>? j;
    try {
      j = await decodeJson(text);
    } catch (_) {
      j = null;
    }
    if (r.statusCode == 200 && j != null && j['ok'] == true) {
      final data = (j['data'] as Map<String, dynamic>?) ?? <String, dynamic>{};
      if (data['warming'] == true) {
        if (cached != null) return _fromCache(cached, offline: false);
        throw const AppError(ErrorKind.warming, 200, 'warming');
      }
      await cache.put(path, text, r.headers.value('etag'), now);
      return Loaded(data, now);
    }
    final err = AppError.fromStatus(r.statusCode ?? 0, j?['error'] as String?);
    if (cached != null && err.retryable) return _fromCache(cached, offline: true);
    if (err.kind == ErrorKind.auth) onUnpaired?.call();
    throw err;
  }

  Future<Map<String, dynamic>> meta({Duration? timeout}) async => (await get('/meta', auth: false, timeout: timeout)).data;

  /// Startup ping (P5-CI): one try at /meta that skips the offline cache, at most [timeout]. Throws a retryable [AppError] when the
  /// server does not answer (Render cold start gives 502/503 or no answer); any other answer means the server is up.
  Future<Map<String, dynamic>> ping({Duration timeout = const Duration(seconds: 8)}) async {
    final r = await _send('GET', '/meta', auth: false, timeout: timeout, retry: false);
    final code = r.statusCode ?? 0;
    if (code == 0 || code >= 500) throw AppError.fromStatus(code, null);
    try {
      final j = _decode((r.data as String?) ?? '');
      return (j['data'] as Map<String, dynamic>?) ?? <String, dynamic>{};
    } catch (_) {
      return <String, dynamic>{};
    }
  }

  /// POST (owner controls). Never cached, never retried automatically (an Idempotency-Key protects a manual retry).
  Future<Map<String, dynamic>> post(String path, Map<String, dynamic> body, {Map<String, String>? headers}) async {
    var r = await _send('POST', path, body: body, headers: headers);
    if (r.statusCode == 401 && await _refreshOnce()) r = await _send('POST', path, body: body, headers: headers);
    final text = (r.data as String?) ?? '';
    Map<String, dynamic>? j;
    try {
      j = text.isEmpty ? null : _decode(text);
    } catch (_) {
      j = null;
    }
    if (r.statusCode == 200 && j != null && j['ok'] == true) return (j['data'] as Map<String, dynamic>?) ?? <String, dynamic>{};
    if (r.statusCode == 401) onUnpaired?.call();
    throw AppError.fromStatus(r.statusCode ?? 0, j?['error'] as String?);
  }

  /// U15 / U19: download a file (PDF / CSV) with the same bearer auth + one refresh. Owner app only; the server refuses demo devices.
  Future<List<int>> download(String path) async {
    Future<Response<dynamic>> go() async {
      try {
        return await _dio.request<dynamic>(path, options: Options(method: 'GET', responseType: ResponseType.bytes, extra: {'auth': true}));
      } on DioException {
        throw const AppError(ErrorKind.network, 0);
      }
    }

    var r = await go();
    if (r.statusCode == 401 && await _refreshOnce()) r = await go();
    if (r.statusCode == 200 && r.data is List<int>) return r.data as List<int>;
    if (r.statusCode == 401) onUnpaired?.call();
    throw AppError.fromStatus(r.statusCode ?? 0, null);
  }

  Future<void> pair(String code, String deviceName) async {
    final r = await _send('POST', '/pair', body: {'code': code, 'device_name': deviceName}, auth: false);
    final raw = r.data;
    final j = raw is String && raw.isNotEmpty ? _decode(raw) : <String, dynamic>{};
    if (r.statusCode == 200 && j['ok'] == true) {
      await tokens.save(j['data'] as Map<String, dynamic>);
      return;
    }
    throw AppError.fromStatus(r.statusCode ?? 0, j['error'] as String?);
  }

  /// Render free tier cold start: retry /meta until it answers or ~90 s pass.
  Future<Map<String, dynamic>> wake({void Function(int seconds)? onTick, Duration step = const Duration(seconds: 5)}) async {
    final sw = Stopwatch()..start();
    while (true) {
      try {
        return await meta();
      } on AppError catch (e) {
        if (!e.retryable || sw.elapsed.inSeconds >= AppConfig.coldStartMaxSeconds) rethrow;
        onTick?.call(sw.elapsed.inSeconds);
        await Future<void>.delayed(step);
      }
    }
  }

  Future<void> forget() async {
    await tokens.clear();
    await cache.clear();
  }
}
