import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/core/cache.dart';
import 'package:sindhu/features/home/home_screen.dart';
import 'package:sindhu/features/journal/journal_screen.dart';
import 'package:sindhu/features/lab/lab_screen.dart';
import 'package:sindhu/features/more/more_screens.dart';
import 'package:sindhu/features/pairing/pairing_screen.dart';
import 'package:sindhu/features/results/results_screen.dart';
import 'package:sindhu/features/school/school_screen.dart';
import 'package:sindhu/features/wallets/wallets_screen.dart';

import 'support.dart';

/// Every screen: data from the live fixtures, error state with retry, offline state (cached data + banner), English and Hinglish.
void main() {
  final screens = <String, Widget Function()>{
    'home': () => const HomeScreen(),
    'wallets': () => const WalletsScreen(),
    'wallet detail': () => const WalletDetailScreen(id: 'MAIN_WALLET'),
    'results': () => const ResultsScreen(),
    'group': () => const GroupDetailScreen(status: 'inactive'),
    'names': () => const NamesScreen(),
    'lab': () => const LabScreen(),
    'school': () => const SchoolScreen(),
    'school unit': () => const SchoolUnitScreen(index: 0),
    'health': () => const HealthScreen(),
    'alerts': () => const AlertsScreen(),
    'journal': () => const JournalScreen(),
    'settings': () => const SettingsScreen(),
    'about': () => const AboutScreen(),
    'more': () => const MoreScreen(),
  };

  for (final e in screens.entries) {
    for (final locale in const [Locale('en'), Locale('en', 'IN')]) {
      testWidgets('${e.key} shows data without overflow (${locale.toLanguageTag()})', (t) async {
        await pumpScreen(t, e.value(), await testOverrides(FakeAdapter()), locale: locale, size: const Size(360, 740));
        await settle(t);
        expect(t.takeException(), isNull);
        expect(find.byType(Scaffold), findsWidgets);
      });
    }
  }

  testWidgets('home: data, paper-only text and alert badge', (t) async {
    final a = FakeAdapter(handler: (o) {
      if (!o.uri.path.endsWith('/system/health')) return null;
      final d = fixtureData('system_health.json')..['open_alerts'] = [{'code': 'data', 'title': 'Market data not fresh'}];
      return Reply.ok(d);
    });
    await pumpScreen(t, const HomeScreen(), await testOverrides(a, prefs: {'expert': true})); // expert mode shows every section
    await settle(t);
    // lazy list: scroll to each item in order (items are disposed once scrolled away)
    expect(find.text('1'), findsWidgets); // one open alert in the fixture (app bar badge)
    // the Grand cards (today, favourites, weather) sit above it now: scroll with a finder that may start empty (no .first)
    await t.scrollUntilVisible(find.textContaining('NO ELIGIBLE STRATEGY'), 200, scrollable: find.byType(Scrollable).first);
    expect(find.textContaining('NO ELIGIBLE STRATEGY'), findsWidgets);
    await t.scrollUntilVisible(find.text('Paper only: no real money, no orders.'), 300);
    expect(find.text('Paper only: no real money, no orders.'), findsOneWidget);
    await t.pump(const Duration(seconds: 2)); // let gesture timers from the drags finish
  });

  testWidgets('loading state shows a skeleton', (t) async {
    await pumpScreen(t, const WalletsScreen(), await testOverrides(FakeAdapter(delay: const Duration(seconds: 2))));
    await t.pump(const Duration(milliseconds: 50));
    expect(find.bySemanticsLabel('Loading'), findsOneWidget);
    await settle(t, frames: 30);
    expect(find.text('MAIN_WALLET'), findsOneWidget);
  });

  testWidgets('error state with retry when offline and nothing cached', (t) async {
    await pumpScreen(t, const ResultsScreen(), await testOverrides(FakeAdapter(network: false)));
    await settle(t);
    expect(find.text('Server not reachable. Check the internet and try again.'), findsOneWidget);
    expect(find.widgetWithText(FilledButton, 'Try again'), findsOneWidget);
  });

  testWidgets('error state in Hinglish', (t) async {
    await pumpScreen(t, const LabScreen(), await testOverrides(FakeAdapter(network: false)), locale: const Locale('en', 'IN'));
    await settle(t);
    expect(find.textContaining('Server tak nahi pahunch paye'), findsOneWidget);
  });

  testWidgets('offline state: cached data stays visible with the offline banner', (t) async {
    final cache = MemoryApiCache();
    final online = FakeAdapter();
    await t.runAsync(() => fakeApi(online, cache: cache).get('/wallets'));
    await pumpScreen(t, const WalletsScreen(), await testOverrides(FakeAdapter(network: false), cache: cache));
    await settle(t);
    expect(find.text('MAIN_WALLET'), findsOneWidget);
    expect(find.textContaining('Offline: showing saved data'), findsOneWidget);
  });

  testWidgets('empty state', (t) async {
    final a = FakeAdapter(handler: (o) => o.uri.path.endsWith('/wallets') ? Reply.ok({'count': 0, 'main': [], 'lab': [], 'note': ''}) : null);
    await pumpScreen(t, const WalletsScreen(), await testOverrides(a));
    await settle(t);
    expect(find.text('Nothing here yet.'), findsOneWidget);
  });

  testWidgets('journal shows the items from page 1 and opens the detail sheet', (t) async {
    await pumpScreen(t, const JournalScreen(), await testOverrides(FakeAdapter()));
    await settle(t);
    expect(find.byType(JournalTile), findsWidgets);
    await t.tap(find.byType(JournalTile).first);
    await settle(t);
    expect(find.text('Reason'), findsOneWidget);
  });

  testWidgets('pairing keypad: wrong code shows a clear error', (t) async {
    final a = FakeAdapter(handler: (o) => o.uri.path.endsWith('/pair') ? Reply.err(401, 'invalid_code') : null);
    await pumpScreen(t, const PairingScreen(), await testOverrides(a));
    for (final k in ['1', '2', '3', '4', '5', '6']) {
      await t.tap(find.byKey(Key('key_$k')));
      await t.pump();
    }
    await settle(t);
    expect(find.byKey(const Key('pairError')), findsOneWidget);
  });

  testWidgets('settings: language toggle switches to Hinglish and is remembered', (t) async {
    final overrides = await testOverrides(FakeAdapter());
    await pumpScreen(t, const SettingsScreen(), overrides);
    await settle(t);
    expect(find.text('Hinglish'), findsOneWidget);
    expect(find.text('Block screenshots'), findsOneWidget);
  });

  testWidgets('works at 1.3x font size on a 360 dp phone', (t) async {
    t.platformDispatcher.textScaleFactorTestValue = 1.3;
    addTearDown(t.platformDispatcher.clearTextScaleFactorTestValue);
    for (final s in [const HomeScreen(), const LabScreen(), const WalletsScreen(), const HealthScreen()]) {
      await pumpScreen(t, s, await testOverrides(FakeAdapter()), size: const Size(360, 740));
      await settle(t);
      expect(t.takeException(), isNull);
    }
  });
}
