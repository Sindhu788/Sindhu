import 'dart:convert';

import 'package:hive_ce/hive.dart';

/// Offline cache: the last good answer per API path, with its ETag and when it was fetched. No tokens are ever stored here.
class CacheEntry {
  const CacheEntry(this.body, this.etag, this.fetchedAt);
  final String body;
  final String? etag;
  final DateTime fetchedAt;
}

abstract class ApiCache {
  CacheEntry? get(String key);
  Future<void> put(String key, String body, String? etag, DateTime at);
  Future<void> touch(String key, DateTime at);
  Future<void> clear();
}

class HiveApiCache implements ApiCache {
  HiveApiCache(this._box);
  final Box<String> _box;

  static Future<HiveApiCache> open(String dir) async {
    Hive.init(dir);
    return HiveApiCache(await Hive.openBox<String>('api_cache_v1'));
  }

  @override
  CacheEntry? get(String key) {
    final raw = _box.get(key);
    if (raw == null) return null;
    try {
      final m = jsonDecode(raw) as Map<String, dynamic>;
      return CacheEntry(m['b'] as String, m['e'] as String?, DateTime.parse(m['t'] as String));
    } catch (_) {
      return null;
    }
  }

  @override
  Future<void> put(String key, String body, String? etag, DateTime at) =>
      _box.put(key, jsonEncode({'b': body, 'e': etag, 't': at.toUtc().toIso8601String()}));

  @override
  Future<void> touch(String key, DateTime at) async {
    final e = get(key);
    if (e != null) await put(key, e.body, e.etag, at);
  }

  @override
  Future<void> clear() => _box.clear();
}

/// In-memory cache for tests and for the first frames before Hive opens.
class MemoryApiCache implements ApiCache {
  final Map<String, CacheEntry> _m = {};
  @override
  CacheEntry? get(String key) => _m[key];
  @override
  Future<void> put(String key, String body, String? etag, DateTime at) async => _m[key] = CacheEntry(body, etag, at);
  @override
  Future<void> touch(String key, DateTime at) async {
    final e = _m[key];
    if (e != null) _m[key] = CacheEntry(e.body, e.etag, at);
  }

  @override
  Future<void> clear() async => _m.clear();
}
