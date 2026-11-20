import 'dart:convert';
import 'dart:io';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sindhu/app/providers.dart';
import 'package:sindhu/core/app_lock.dart';
import 'package:sindhu/core/api.dart';
import 'package:sindhu/core/cache.dart';
import 'package:sindhu/core/config.dart';
import 'package:sindhu/core/theme.dart';
import 'package:sindhu/l10n/app_localizations.dart';

/// Live API answers captured 2026-11-19 (device id replaced). Used for contract and screen tests.
String fixture(String name) => File('test/fixtures/$name').readAsStringSync();
Map<String, dynamic> fixtureData(String name) => (jsonDecode(fixture(name)) as Map<String, dynamic>)['data'] as Map<String, dynamic>;

const fixtureByPath = {
  '/me': 'me.json',
  '/meta': 'meta.json',
  '/home': 'home.json',
  '/wallets': 'wallets.json',
  '/wallets/MAIN_WALLET': 'wallets_MAIN_WALLET.json',
  '/journal': 'journal.json',
  '/results': 'results.json',
  '/portfolio-lab': 'portfolio-lab.json',
  '/school': 'school.json',
  '/system/health': 'system_health.json',
  '/lab/wallets': 'lab_wallets.json',
  '/lab/wallets/LAB-1': 'lab_wallets_LAB-1.json',
  '/lab/wallets/LAB-2': 'lab_wallets_LAB-2.json',
  '/lab/wallets/LAB-2/trades': 'lab_trades.json',
  '/lab/wallets/LAB-2/equity': 'lab_equity.json',
  '/app_version': 'app_version.json',
  // Grand plan endpoints (generated from the server code with the repo's research result files, 2026-11-20)
  '/flags': 'grand_flags.json',
  '/research/integrity': 'grand_research_integrity.json',
  '/research/prereg': 'grand_research_prereg.json',
  '/research/health': 'grand_research_health.json',
  '/research/health/GP-S43': 'grand_research_health_GP-S43.json',
  '/research/explorer/GP-S44': 'grand_research_explorer_GP-S44.json',
  '/research/explorer/GP-S43': 'grand_research_explorer_GP-S44.json',
  '/research/experiments': 'grand_research_experiments.json',
  '/risk/readiness': 'grand_risk_readiness.json',
  '/risk/decay': 'grand_risk_decay.json',
  '/risk/breakers': 'grand_risk_breakers.json',
  '/risk/portfolio': 'grand_risk_portfolio.json',
  '/risk/regime': 'grand_risk_regime.json',
  '/risk/signals': 'grand_risk_signals.json',
  '/forward_test': 'grand_forward_test.json',
  '/ops/backup': 'grand_ops_backup.json',
  '/today': 'grand_today.json',
  '/changes': 'grand_changes.json',
  '/search': 'grand_search.json',
  '/summary/daily': 'grand_summary_daily.json',
  '/summary/weekly': 'grand_summary_daily.json',
  '/compare': 'grand_compare.json',
  '/notes': 'grand_notes.json',
  '/alert_prefs': 'grand_alert_prefs.json',
};

class Reply {
  const Reply(this.status, this.body, {this.headers = const {}});
  final int status;
  final String body;
  final Map<String, List<String>> headers;
  static Reply ok(Map<String, dynamic> data, {String? etag}) =>
      Reply(200, jsonEncode({'ok': true, 'data': data, 'error': null, 'ts': '2026-11-19T06:00:00Z'}), headers: {if (etag != null) 'etag': [etag]});
  static Reply err(int status, String code) => Reply(status, jsonEncode({'ok': false, 'data': null, 'error': code, 'ts': 'x'}));
}

/// A dio adapter answering from a handler (or the live fixtures). `network: true` simulates no internet.
class FakeAdapter implements HttpClientAdapter {
  FakeAdapter({this.handler, this.network = true, this.delay = Duration.zero});
  Reply? Function(RequestOptions o)? handler;
  bool network;
  Duration delay;
  final requests = <RequestOptions>[];

  @override
  Future<ResponseBody> fetch(RequestOptions o, Stream<Uint8List>? requestStream, Future<void>? cancelFuture) async {
    requests.add(o);
    if (delay > Duration.zero) await Future<void>.delayed(delay);
    if (!network) throw DioException.connectionError(requestOptions: o, reason: 'offline');
    final path = o.uri.path.replaceFirst(AppConfig.apiPrefix, '');
    Reply? r = handler?.call(o);
    if (r == null) {
      final name = fixtureByPath[path] ?? (path == '/alerts' ? null : null);
      if (path == '/alerts') {
        r = Reply.ok({'open': 1, 'items': [
          {'code': 'data', 'title': 'Market data not fresh', 'detail': 'latest closed 1d candle 2026-11-17', 'open': true, 'opened_text': '19 Nov 03:00 UTC (08:00 PKT)', 'reminders': 0},
          {'code': 'tracker', 'title': 'Shadow tracker record missing', 'detail': 'fixed', 'open': false, 'opened_text': 'x', 'resolved_text': '19 Nov 04:00 UTC (09:00 PKT)', 'reminders': 1},
        ]});
      } else if (path.startsWith('/positions')) {
        r = Reply(200, fixture('positions_status_open.json'));
      } else if (path == '/candles') {
        r = Reply.ok({'symbol': 'BTCUSDT', 'tf': '4h', 'candles': [
          for (var i = 0; i < 40; i++) {'t': 1794960000000 + i * 14400000, 'o': 100.0 + i, 'h': 104.0 + i, 'l': 97.0 + i, 'c': 101.0 + i + (i.isEven ? 2 : -2), 'v': 5}
        ]});
      } else if (name != null) {
        r = Reply(200, fixture(name), headers: {'etag': ['"$name"']});
      } else {
        r = Reply.err(404, 'not_found');
      }
    }
    return ResponseBody.fromString(r.body, r.status, headers: {Headers.contentTypeHeader: ['application/json'], ...r.headers});
  }

  @override
  void close({bool force = false}) {}
}

class FakeTokens implements TokenStore {
  FakeTokens({this.a = 'access-test', this.r = 'refresh-test'});
  String? a, r;
  @override
  Future<String?> access() async => a;
  @override
  Future<String?> refresh() async => r;
  @override
  Future<String?> pairedAt() async => '2026-11-19T05:40:00Z';
  @override
  Future<void> save(Map<String, dynamic> b) async {
    a = b['access_token'] as String;
    r = b['refresh_token'] as String;
  }

  @override
  Future<void> clear() async => a = r = null;
}

Dio fakeDio(FakeAdapter adapter) => Dio(BaseOptions(baseUrl: AppConfig.baseUrl + AppConfig.apiPrefix, validateStatus: (_) => true, responseType: ResponseType.plain))
  ..httpClientAdapter = adapter;

Api fakeApi(FakeAdapter adapter, {ApiCache? cache, TokenStore? tokens}) =>
    Api(tokens ?? FakeTokens(), cache ?? MemoryApiCache(), dio: fakeDio(adapter), retrySleep: (_) async {});

Future<List<Override>> testOverrides(FakeAdapter adapter,
    {ApiCache? cache, Map<String, Object> prefs = const {}, LockStore? lockStore, Biometric? biometric}) async {
  SharedPreferences.setMockInitialValues({'tour_done': true, ...prefs});
  final p = await SharedPreferences.getInstance();
  final c = cache ?? MemoryApiCache();
  final tokens = FakeTokens();
  return [
    prefsProvider.overrideWithValue(p),
    cacheProvider.overrideWithValue(c),
    tokenStoreProvider.overrideWithValue(tokens),
    lockStoreProvider.overrideWithValue(lockStore ?? MemoryLockStore()),
    biometricProvider.overrideWithValue(biometric ?? FakeBiometric()),
    apiProvider.overrideWith((ref) {
      final api = fakeApi(adapter, cache: c, tokens: tokens);
      api.onUnpaired = () => ref.read(unpairedTickProvider.notifier).state++;
      return api;
    }),
  ];
}

/// Pumps one screen inside MaterialApp with the given theme + locale.
Future<void> pumpScreen(WidgetTester t, Widget screen, List<Override> overrides,
    {Brightness brightness = Brightness.dark, Locale locale = const Locale('en'), Size size = const Size(390, 844)}) async {
  t.view.physicalSize = size * 3;
  t.view.devicePixelRatio = 3;
  addTearDown(t.view.resetPhysicalSize);
  addTearDown(t.view.resetDevicePixelRatio);
  await t.pumpWidget(ProviderScope(
    overrides: overrides,
    child: MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: buildTheme(brightness),
      locale: locale,
      supportedLocales: L.supportedLocales,
      localizationsDelegates: const [L.delegate, GlobalMaterialLocalizations.delegate, GlobalWidgetsLocalizations.delegate, GlobalCupertinoLocalizations.delegate],
      home: screen,
    ),
  ));
}

/// Let futures resolve without waiting for endless animations (brain, skeleton) to settle.
Future<void> settle(WidgetTester t, {int frames = 12}) async {
  for (var i = 0; i < frames; i++) {
    await t.pump(const Duration(milliseconds: 100));
  }
}

/// Real Inter font in golden images (flutter test uses a box font otherwise).
Future<void> loadFonts() async {
  final loader = FontLoader('Inter');
  for (final f in ['Inter-Regular.ttf', 'Inter-SemiBold.ttf', 'Inter-Bold.ttf']) {
    loader.addFont(Future.value(ByteData.view(File('assets/fonts/$f').readAsBytesSync().buffer)));
  }
  await loader.load();
  final icons = FontLoader('MaterialIcons');
  final root = Platform.environment['FLUTTER_ROOT'] ?? 'D:/dev/flutter';
  final iconFile = File('$root/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf');
  if (iconFile.existsSync()) {
    icons.addFont(Future.value(ByteData.view(iconFile.readAsBytesSync().buffer)));
    await icons.load();
  }
}

class FakeBiometric implements Biometric {
  FakeBiometric({this.has = true, this.result = true});
  bool has, result;
  int asked = 0;
  @override
  Future<bool> available() async => has;
  @override
  Future<bool> authenticate(String reason) async {
    asked++;
    return result;
  }
}
