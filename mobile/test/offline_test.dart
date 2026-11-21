import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/core/cache.dart';
import 'package:sindhu/features/ggm/ggm_screens.dart';
import 'package:sindhu/features/home/home_screen.dart';
import 'package:sindhu/features/lab/lab_wallets_screen.dart';
import 'package:sindhu/widgets/common.dart';

import 'support.dart';

/// GGM M4: flight mode (simulated: every request fails like a phone without network). Screens that were opened once before render
/// from the offline cache with the offline banner; a screen never opened before shows the friendly waking / offline state with an
/// automatic retry countdown and a manual "Try again" button; nothing crashes.
void main() {
  Future<MemoryApiCache> warmCache(List<String> paths) async {
    final cache = MemoryApiCache();
    final online = FakeAdapter();
    for (final p in paths) {
      await fakeApi(online, cache: cache).get(p);
    }
    return cache;
  }

  final cached = <String, (Widget Function(), List<String>, String)>{
    'scorecard': (() => const ScorecardScreen(), ['/ggm/scorecard'], 'Pass: 0 / 45'),
    'leaderboard': (() => const LeaderboardScreen(), ['/ggm/leaderboard'], 'Leaderboard'),
    'heatmap': (() => const HeatmapScreen(), ['/ggm/heatmap'], 'Monthly heatmap'),
    'alerts': (() => const GgmAlertsScreen(), ['/ggm/alerts'], 'Alerts & Errors'),
    'custom_lab': (() => const CustomLabScreen(), ['/ggm/lab'], 'phone-lab'),
    'lab_detail': (() => const GgmLabDetailScreen(id: 'LAB-c0ffee01'), ['/ggm/lab/LAB-c0ffee01'], 'phone-lab'),
    'lab_wallets': (() => const LabWalletsScreen(), ['/lab/wallets'], 'LAB wallets'),
  };

  for (final e in cached.entries) {
    testWidgets('offline: ${e.key} renders from the cache with the offline banner', (t) async {
      final cache = await t.runAsync(() => warmCache(e.value.$2));
      await pumpScreen(t, e.value.$1(), await testOverrides(FakeAdapter(network: false), cache: cache!), size: const Size(360, 2400));
      await settle(t);
      expect(t.takeException(), isNull);
      expect(find.textContaining(e.value.$3), findsWidgets);
      expect(find.textContaining('Offline: showing saved data'), findsOneWidget);
    });
  }

  testWidgets('offline + nothing cached: friendly state, countdown, retry button, no crash', (t) async {
    await pumpScreen(t, const ScorecardScreen(), await testOverrides(FakeAdapter(network: false)), size: const Size(360, 740));
    await settle(t);
    expect(t.takeException(), isNull);
    expect(find.byType(WakeRetryView), findsOneWidget);
    expect(find.textContaining('Server not reachable'), findsOneWidget);
    expect(find.textContaining('Trying again in'), findsOneWidget);
    expect(find.widgetWithText(FilledButton, 'Try again'), findsOneWidget);
  });

  testWidgets('server waking (503) then up: the screen retries by itself and shows data', (t) async {
    var calls = 0;
    final adapter = FakeAdapter(handler: (o) {
      if (!o.uri.path.endsWith('/ggm/scorecard')) return null;
      calls++;
      return calls <= 4 ? Reply.err(503, 'unavailable') : null;    // the client's own 3 retries + 1 more, then the fixture
    });
    WakeRetryView.tries = 0;
    await pumpScreen(t, const ScorecardScreen(), await testOverrides(adapter), size: const Size(390, 6000));
    await settle(t);
    expect(find.byType(WakeRetryView), findsOneWidget);
    await settle(t, frames: 170);                                  // 15 s countdown -> automatic retry
    expect(find.text('Pass: 0 / 45'), findsOneWidget);
  });

  testWidgets('offline home still opens (cached home + GGM cards hidden when they were never loaded)', (t) async {
    final cache = await t.runAsync(() => warmCache(['/home', '/system/health']));
    await pumpScreen(t, const HomeScreen(), await testOverrides(FakeAdapter(network: false), cache: cache!), size: const Size(360, 2400));
    await settle(t);
    expect(t.takeException(), isNull);
    expect(find.textContaining('Offline: showing saved data'), findsWidgets);
  });
}
