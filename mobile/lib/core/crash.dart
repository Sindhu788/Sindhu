import 'dart:async';

import 'api.dart';
import 'config.dart';

/// GGM M3: crash reports without any third party. The app sanitises first (the server sanitises again, paper_trading/ggm_crash.py):
/// no tokens, no secrets, no e-mail addresses, no URL queries and no money-like numbers ever leave the phone. Each distinct crash is
/// sent at most once per app run, at most [maxPerRun] per run, and never blocks the UI (fire and forget, errors swallowed).
class CrashReporter {
  CrashReporter(this.api, {this.maxPerRun = 10});
  final Api api;
  final int maxPerRun;
  final _sent = <String>{};
  String screen = '';

  static final _rules = <(RegExp, String)>[
    (RegExp(r'bearer\s+[A-Za-z0-9._~+/=-]+', caseSensitive: false), 'Bearer [redacted]'),
    (RegExp(r'(token|secret|password|passwd|pin|api[_-]?key|authorization|cookie)(\s*[:=]\s*)\S+', caseSensitive: false), r'$1$2[redacted]'),
    (RegExp(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'), '[email]'),
    (RegExp(r'(https?://[^\s?#]+)\?\S*'), r'$1?[query]'),
    (RegExp(r'\b[A-Fa-f0-9]{24,}\b'), '[hex]'),
    (RegExp(r'\b[A-Za-z0-9_\-+/]{32,}={0,2}'), '[token]'),
    (RegExp(r'[$€£₹]\s?-?\d[\d,]*(\.\d+)?'), '[amount]'),
    (RegExp(r'(?<![\w.:])-?\d{1,3}(,\d{3})+(\.\d+)?(?![\w.])'), '[amount]'),
    (RegExp(r'(?<![\w.:])-?\d+\.\d{2,}(?![\w.])'), '[number]'),
  ];

  /// Pure (unit-tested): the same rules as the server.
  static String sanitize(String? text, int limit) {
    var s = text ?? '';
    for (final r in _rules) {
      s = s.replaceAllMapped(r.$1, (m) {
        var out = r.$2;
        for (var i = 1; i <= m.groupCount; i++) {
          out = out.replaceAll('\$$i', m.group(i) ?? '');
        }
        return out;
      });
    }
    return s.length > limit ? s.substring(0, limit) : s;
  }

  Map<String, dynamic> build(Object error, StackTrace? stack, {String kind = ''}) => {
        'kind': sanitize(kind.isEmpty ? error.runtimeType.toString() : kind, 60),
        'message': sanitize(error.toString(), 500),
        'stack': sanitize(stack?.toString(), 4000),
        'screen': sanitize(screen, 80),
        'app_version': AppConfig.appVersion,
        'platform': 'android',
      };

  Future<void> report(Object error, StackTrace? stack, {String kind = ''}) async {
    try {
      final body = build(error, stack, kind: kind);
      final key = '${body['kind']}|${body['message']}|${body['screen']}';
      if (_sent.contains(key) || _sent.length >= maxPerRun) return;
      _sent.add(key);
      await api.post('/crash', body).timeout(const Duration(seconds: 20));
    } catch (_) {
      // a crash report must never cause a second crash
    }
  }
}
