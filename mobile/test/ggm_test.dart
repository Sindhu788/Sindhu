import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/core/control.dart';
import 'package:sindhu/core/crash.dart';
import 'package:sindhu/data/ggm.dart';
import 'package:sindhu/data/grand.dart';
import 'package:sindhu/features/ggm/ggm_screens.dart';
import 'package:sindhu/features/usability/usability.dart';

import 'support.dart';

/// GGM Phase 4 app: edge card + performance strip (R6, P1), scorecard (R1), leaderboard (T5), heatmap (T9), alerts & errors (W8),
/// trade replay (T4), custom LAB list / create / detail with per-strategy controls (M1), devices (M6), crash reports (M3), widget text (M2).
/// Fixtures come from the server code (scripts/gen_mobile_ggm_fixtures.py). 360 dp phone + 1.3x text, English + Hinglish, dark + light.
void main() {
  final screens = <String, Widget Function()>{
    'home_cards': () => const Scaffold(body: SingleChildScrollView(child: Column(children: [EdgeCard(), PerfStrip()]))),
    'scorecard': () => const ScorecardScreen(),
    'leaderboard': () => const LeaderboardScreen(),
    'heatmap': () => const HeatmapScreen(),
    'alerts': () => const GgmAlertsScreen(),
    'replay': () => const TradeReplayScreen(id: 'LW-fixture01'),
    'custom_lab': () => const CustomLabScreen(),
    'new_custom_lab': () => const NewCustomLabScreen(),
    'lab_detail_auto': () => const GgmLabDetailScreen(id: 'LAB-2'),
    'lab_detail_custom': () => const GgmLabDetailScreen(id: 'LAB-c0ffee01'),
    'devices': () => const DevicesScreen(),
  };

  for (final e in screens.entries) {
    for (final hi in [false, true]) {
      testWidgets('${e.key} renders without overflow (360 dp, 1.3x text, ${hi ? 'Hinglish light' : 'English dark'})', (t) async {
        await pumpScreen(t, MediaQuery(data: const MediaQueryData(textScaler: TextScaler.linear(1.3)), child: e.value()),
            await testOverrides(FakeAdapter(), prefs: hi ? {'lang': 'hi'} : {}),
            locale: hi ? const Locale('en', 'IN') : const Locale('en'), size: const Size(360, 740), brightness: hi ? Brightness.light : Brightness.dark);
        await settle(t);
        expect(t.takeException(), isNull);
      });
    }
  }

  testWidgets('edge card + performance strip: three separate rows, after fees', (t) async {
    await pumpScreen(t, const Scaffold(body: SingleChildScrollView(child: Column(children: [EdgeCard(), PerfStrip()]))), await testOverrides(FakeAdapter()),
        size: const Size(390, 3000));
    await settle(t);
    expect(find.text('0/45'), findsOneWidget);
    expect(find.text('MAIN (epoch 2)'), findsOneWidget);
    expect(find.textContaining('LAB (sab wallets'), findsOneWidget);
    expect(find.textContaining('Forward test (S-A-vt'), findsOneWidget);
    expect(find.textContaining('always separate'), findsOneWidget);
    await t.tap(find.text('Today'));
    await settle(t, frames: 3);
    expect(t.takeException(), isNull);
  });

  testWidgets('scorecard says 0 / 45 and that it is report only', (t) async {
    await pumpScreen(t, const ScorecardScreen(), await testOverrides(FakeAdapter()), size: const Size(390, 6000));
    await settle(t);
    expect(find.text('Pass: 0 / 45'), findsOneWidget);
    expect(find.textContaining('never changes MAIN'), findsOneWidget);
  });

  testWidgets('custom LAB detail shows the manual pause with its reason', (t) async {
    await pumpScreen(t, const GgmLabDetailScreen(id: 'LAB-c0ffee01'), await testOverrides(FakeAdapter()), size: const Size(390, 3000));
    await settle(t);
    expect(find.text('Manually paused'), findsOneWidget);
    expect(find.textContaining('Manually paused by'), findsOneWidget);
    expect(find.text('Resume'), findsOneWidget);
  });

  testWidgets('new custom LAB: a bad name shows the rule and sends nothing', (t) async {
    final adapter = FakeAdapter();
    await pumpScreen(t, const NewCustomLabScreen(), await testOverrides(adapter), size: const Size(390, 3000));
    await settle(t);
    await t.enterText(find.byType(TextField).first, 'has space');
    await t.scrollUntilVisible(find.text('Create LAB wallet'), 400, scrollable: find.byType(Scrollable).first);   // long strategy list: the button is built lazily
    await t.tap(find.text('Create LAB wallet'));
    await settle(t, frames: 3);
    await t.scrollUntilVisible(find.textContaining('no spaces'), -400, scrollable: find.byType(Scrollable).first);
    expect(find.textContaining('no spaces'), findsOneWidget);
    expect(adapter.requests.where((r) => r.uri.path.contains('/control/')), isEmpty);
  });

  test('client rules match the server', () {
    expect(labNameProblem('ab'), 'length');
    expect(labNameProblem('has space'), 'chars');
    expect(labNameProblem('lab-3'), 'reserved');
    expect(labNameProblem('MAIN'), 'reserved');
    expect(labNameProblem('test-4h'), isNull);
    expect(labBalanceOk(9.99), isFalse);
    expect(labBalanceOk(10000), isTrue);
    expect(isAnyLabWallet('LAB-c0ffee01'), isTrue);
    expect(isAnyLabWallet('MAIN_WALLET'), isFalse);
  });

  test('control: per-strategy pause and custom create use the control token; MAIN refused locally', () async {
    final adapter = FakeAdapter(handler: (o) {
      if (o.uri.path.endsWith('/control/session')) return Reply.ok({'control_token': 'ctl-test', 'expires_in': 600});
      if (o.uri.path.endsWith('/control/action')) return Reply.ok({'done': 'ok'});
      return null;
    });
    final c = ControlClient(fakeApi(adapter));
    const proof = {'method': 'pin', 'ok': true, 'at': '2026-11-20T01:00:00Z'};
    await c.strategy('LAB-c0ffee01', 's40', pause: false, confirmDecay: true, reauth: proof);
    final body = jsonDecode(jsonEncode(adapter.requests.last.data)) as Map<String, dynamic>;
    expect(body['action'], 'lab_strategy_resume');
    expect(body['target'], 'LAB-c0ffee01:s40');
    expect(body['confirm_decay'], isTrue);
    expect(adapter.requests.last.headers['X-Control-Token'], 'ctl-test');
    await c.createCustomLab('phone-lab', 150, ['s40'], 'none', reauth: proof);
    final b2 = jsonDecode(jsonEncode(adapter.requests.last.data)) as Map<String, dynamic>;
    expect(b2['action'], 'lab_custom_create');
    expect((b2['params'] as Map<String, dynamic>)['start_balance'], 150);
    final before = adapter.requests.length;
    await expectLater(c.strategy('MAIN_WALLET', 's40', pause: true, reauth: proof), throwsArgumentError);
    expect(adapter.requests.length, before);
  });

  test('crash reports: sanitised like the server, each crash once', () async {
    final s = CrashReporter.sanitize(
        'Bearer abc.def token=supersecret owner@example.com https://x.io/a?k=v balance \$1,234.56 pnl 12.3456 at main.dart:42 ${'f' * 40}', 2000);
    for (final bad in ['abc.def', 'supersecret', 'owner@example.com', 'k=v', '1,234.56', '12.3456', 'f' * 40]) {
      expect(s.contains(bad), isFalse, reason: bad);
    }
    expect(s.contains('main.dart:42'), isTrue);
    final adapter = FakeAdapter(handler: (o) => o.uri.path.endsWith('/crash') ? Reply.ok({'stored': true}) : null);
    final r = CrashReporter(fakeApi(adapter));
    await r.report(StateError('boom'), StackTrace.current);
    await r.report(StateError('boom'), StackTrace.current);
    expect(adapter.requests.where((x) => x.uri.path.endsWith('/crash')).length, 1);
    final sent = jsonDecode(jsonEncode(adapter.requests.last.data)) as Map<String, dynamic>;
    expect(sent['kind'], 'StateError');
    expect(sent.keys.toSet(), {'kind', 'message', 'stack', 'screen', 'app_version', 'platform'});
  });

  test('home widget lines: forward day + edge status, today MAIN and LAB separate', () {
    final w = J.of(fixtureData('ggm_widget.json'));
    final (a, b) = widgetText(w);
    expect(a, startsWith('Forward day '));
    expect(a, contains('Pass 0/45'));
    expect(b, startsWith('Today MAIN '));
    expect(b, contains(' · LAB '));
  });
}
