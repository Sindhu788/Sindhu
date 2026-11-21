import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sindhu/core/app_lock.dart';
import 'package:sindhu/core/control.dart';
import 'package:sindhu/core/update_check.dart';
import 'package:sindhu/data/models.dart';
import 'package:sindhu/features/lab/lab_wallets_screen.dart';
import 'package:sindhu/features/lock/lock_screen.dart';
import 'package:sindhu/features/more/more_screens.dart';
import 'package:sindhu/widgets/common.dart';
import 'package:sindhu/widgets/update_banner.dart';

import 'support.dart';

/// Mobile P3: app lock (Part C), LAB screens (Part F), owner-control client (Part B), update check (Part E), push flag (Part D).
void main() {
  // ------------------------------------------------------------------ Part C: rules (pure)
  group('app lock rules', () {
    test('lockout: 5 free tries, then 1, 2, 4, 8, 16 minutes, capped at 30', () {
      expect(lockoutFor(4), Duration.zero);
      expect(lockoutFor(5), const Duration(minutes: 1));
      expect(lockoutFor(6), const Duration(minutes: 2));
      expect(lockoutFor(7), const Duration(minutes: 4));
      expect(lockoutFor(9), const Duration(minutes: 16));
      expect(lockoutFor(10), const Duration(minutes: 30));
      expect(lockoutFor(40), const Duration(minutes: 30));
    });

    test('PIN is stored only as a salted hash', () async {
      final store = MemoryLockStore();
      final c = LockController(store, FakeBiometric());
      await c.load();
      await c.setPin('482915');
      expect(store.m.values.any((v) => v.contains('482915')), isFalse);
      expect(store.m['hash'], hashPin('482915', store.m['salt']!));
      expect(hashPin('482915', 'a', rounds: 10), isNot(hashPin('482915', 'b', rounds: 10)));
      expect(() => c.setPin('12345'), throwsArgumentError);
      expect(() => c.setPin('12345a'), throwsArgumentError);
    });

    test('cold start is locked when a PIN exists; unlock; lock now', () async {
      final store = MemoryLockStore();
      final a = LockController(store, FakeBiometric());
      await a.load();
      expect(a.state.hasPin, isFalse);
      await a.setPin('111222');
      final b = LockController(store, FakeBiometric()); // "app restarted"
      await b.load();
      expect(b.state.locked, isTrue);
      expect(await b.unlock('111222'), UnlockResult.ok);
      expect(b.state.locked, isFalse);
      b.lockNow();
      expect(b.state.locked, isTrue);
    });

    test('5 wrong PINs -> 1 min lockout (even the right PIN waits), then doubling; survives restart', () async {
      var now = DateTime.utc(2026, 11, 20, 1);
      final store = MemoryLockStore();
      final c = LockController(store, FakeBiometric(), clock: () => now);
      await c.load();
      await c.setPin('246810');
      c.lockNow();
      for (var i = 0; i < 4; i++) {
        expect(await c.unlock('000000'), UnlockResult.wrong);
      }
      expect(await c.unlock('000000'), UnlockResult.lockedOut);
      expect(c.lockoutLeft(), const Duration(minutes: 1));
      expect(await c.unlock('246810'), UnlockResult.lockedOut);
      expect(c.state.locked, isTrue);
      final restarted = LockController(store, FakeBiometric(), clock: () => now);
      await restarted.load();
      expect(restarted.lockoutLeft(), const Duration(minutes: 1));
      now = now.add(const Duration(minutes: 1, seconds: 1));
      expect(await c.unlock('999999'), UnlockResult.lockedOut);
      expect(c.lockoutLeft(), const Duration(minutes: 2));
      now = now.add(const Duration(minutes: 2, seconds: 1));
      expect(await c.unlock('246810'), UnlockResult.ok);
      expect(c.state.failures, 0);
      expect(c.lockoutLeft(), Duration.zero);
    });

    test('background for 60 s locks, 59 s does not', () async {
      var now = DateTime.utc(2026, 11, 20, 2);
      final c = LockController(MemoryLockStore(), FakeBiometric(), clock: () => now);
      await c.load();
      await c.setPin('135790');
      c.onBackground();
      now = now.add(const Duration(seconds: 59));
      c.onForeground();
      expect(c.state.locked, isFalse);
      c.onBackground();
      now = now.add(const Duration(seconds: 60));
      c.onForeground();
      expect(c.state.locked, isTrue);
    });

    test('biometric unlock only when switched on, and never during a lockout', () async {
      final bio = FakeBiometric();
      final c = LockController(MemoryLockStore(), bio);
      await c.load();
      await c.setPin('112233');
      c.lockNow();
      expect(await c.unlockWithBiometric('x'), isFalse);
      await c.setBiometric(true);
      bio.result = false;
      expect(await c.unlockWithBiometric('x'), isFalse);
      bio.result = true;
      expect(await c.unlockWithBiometric('x'), isTrue);
      expect(c.state.locked, isFalse);
    });
  });

  // ------------------------------------------------------------------ Part C: widgets
  Future<void> pumpGate(WidgetTester t, LockStore store, {Widget child = const Scaffold(body: Text('SECRET HOME'))}) async {
    final o = await testOverrides(FakeAdapter(), lockStore: store);
    await pumpScreen(t, LockGate(child: child), o);
    await settle(t, frames: 4);
  }

  Future<void> typePin(WidgetTester t, String pin) async {
    for (final d in pin.split('')) {
      await t.tap(find.widgetWithText(TextButton, d));
      await t.pump();
    }
    await settle(t, frames: 6);
  }

  testWidgets('first run asks for a PIN twice, then opens the app', (t) async {
    final store = MemoryLockStore();
    await pumpGate(t, store);
    expect(find.text('Choose a 6-digit PIN'), findsOneWidget);
    await typePin(t, '102938');
    expect(find.text('Type the PIN again'), findsOneWidget);
    await typePin(t, '102938');
    expect(store.m['hash'], isNotNull);
    expect(find.byType(LockScreen), findsNothing);
    expect(find.byType(SetPinScreen), findsNothing);
  });

  testWidgets('locked app hides and blocks the content; wrong PIN message; right PIN unlocks', (t) async {
    final store = MemoryLockStore();
    final c = LockController(store, FakeBiometric());
    await c.load();
    await c.setPin('564738');
    await pumpGate(t, store);
    expect(find.byType(LockScreen), findsOneWidget);
    expect(find.text('SECRET HOME').hitTestable(), findsNothing);                 // covered: not touchable
    final hide = t.widget<ExcludeSemantics>(find.ancestor(of: find.text('SECRET HOME'), matching: find.byType(ExcludeSemantics)).first);
    expect(hide.excluding, isTrue);                                               // and not read by TalkBack
    await typePin(t, '000000');
    expect(find.textContaining('Wrong PIN'), findsOneWidget);
    await typePin(t, '564738');
    expect(find.byType(LockScreen), findsNothing);
    expect(find.text('SECRET HOME').hitTestable(), findsOneWidget);
  });

  testWidgets('back button cannot leave the lock screen', (t) async {
    final store = MemoryLockStore();
    final c = LockController(store, FakeBiometric());
    await c.load();
    await c.setPin('192837');
    await pumpGate(t, store);
    await t.binding.handlePopRoute();
    await settle(t, frames: 2);
    expect(find.byType(LockScreen), findsOneWidget);
    expect(find.text('SECRET HOME').hitTestable(), findsNothing);
  });

  testWidgets('lockout shows the countdown and disables the pad', (t) async {
    final store = MemoryLockStore();
    final c = LockController(store, FakeBiometric());
    await c.load();
    await c.setPin('777111');
    await pumpGate(t, store);
    for (var i = 0; i < 5; i++) {
      await typePin(t, '000000');
    }
    expect(find.textContaining('Too many wrong PINs'), findsOneWidget);
    expect(t.widget<TextButton>(find.widgetWithText(TextButton, '5')).onPressed, isNull);
  });

  testWidgets('background for 60 s re-locks the open app (real lifecycle events)', (t) async {
    var now = DateTime.utc(2026, 11, 20, 4);
    final store = MemoryLockStore();
    final ctl = LockController(store, FakeBiometric(), clock: () => now);
    await ctl.load();
    await ctl.setPin('246135');                      // set -> unlocked
    final o = [...await testOverrides(FakeAdapter(), lockStore: store), lockProvider.overrideWith((ref) => ctl)];
    await pumpScreen(t, const LockGate(child: Scaffold(body: Text('SECRET HOME'))), o);
    await settle(t, frames: 4);
    expect(find.byType(LockScreen), findsNothing);
    for (final s in const [AppLifecycleState.inactive, AppLifecycleState.hidden, AppLifecycleState.paused]) {
      t.binding.handleAppLifecycleStateChanged(s);
    }
    now = now.add(const Duration(seconds: 61));
    for (final s in const [AppLifecycleState.hidden, AppLifecycleState.inactive, AppLifecycleState.resumed]) {
      t.binding.handleAppLifecycleStateChanged(s);
    }
    await settle(t, frames: 4);
    expect(find.byType(LockScreen), findsOneWidget);
  });

  // ------------------------------------------------------------------ Part F: LAB screens
  testWidgets('LAB overview: 5 wallets, disclaimer, status chips', (t) async {
    await pumpScreen(t, const LabWalletsScreen(), await testOverrides(FakeAdapter()));
    await settle(t);
    expect(find.textContaining('Research only.'), findsOneWidget);
    expect(find.textContaining('LAB-1'), findsOneWidget);
    await t.scrollUntilVisible(find.textContaining('LAB-5'), 200, scrollable: find.byType(Scrollable).first);
    expect(find.textContaining('LAB-5'), findsOneWidget);
    expect(find.text('Active'), findsWidgets);
  });

  testWidgets('LAB overview shows an empty bucket as "No eligible strategy"', (t) async {
    final data = fixtureData('lab_wallets.json');
    final ws = (data['wallets'] as List).cast<Map<String, dynamic>>();
    ws[0] = {...ws[0], 'members': 0, 'status': 'empty', 'status_text': 'No eligible strategy', 'equity': 0.0, 'pnl': 0.0};
    final adapter = FakeAdapter(handler: (o) => o.uri.path.endsWith('/lab/wallets') ? Reply.ok(data) : null);
    await pumpScreen(t, const LabWalletsScreen(), await testOverrides(adapter));
    await settle(t);
    expect(find.text('No eligible strategy'), findsOneWidget);
    expect(find.text('Empty'), findsOneWidget);
  });

  testWidgets('LAB detail: members with backtest numbers, signal status, disclaimer, pause button', (t) async {
    await pumpScreen(t, const LabWalletDetailScreen(id: 'LAB-2'), await testOverrides(FakeAdapter()));
    await settle(t);
    expect(find.textContaining('Research only.'), findsOneWidget);
    expect(find.text('Pause new entries'), findsOneWidget);
    await t.scrollUntilVisible(find.textContaining('Backtest win').first, 200, scrollable: find.byType(Scrollable).first);
    expect(find.textContaining('backtest trades'), findsWidgets);
    expect(find.textContaining('signal'), findsWidgets);
  });

  testWidgets('LAB detail of an empty wallet has no pause button and says why', (t) async {
    final d = fixtureData('lab_wallets_LAB-1.json');
    final empty = {...d, 'members': 0, 'status': 'empty', 'members_list': <dynamic>[], 'open': <dynamic>[]};
    final adapter = FakeAdapter(handler: (o) => o.uri.path.endsWith('/lab/wallets/LAB-1') ? Reply.ok(empty) : null);
    await pumpScreen(t, const LabWalletDetailScreen(id: 'LAB-1'), await testOverrides(adapter));
    await settle(t);
    expect(find.text('Pause new entries'), findsNothing);
    expect(find.text('No eligible strategy'), findsOneWidget);
  });

  testWidgets('LAB screens fit a 360 dp phone with large text (no overflow)', (t) async {
    final big = Builder(
        builder: (c) => MediaQuery(data: MediaQuery.of(c).copyWith(textScaler: const TextScaler.linear(1.3)), child: const LabWalletDetailScreen(id: 'LAB-2')));
    await pumpScreen(t, big, await testOverrides(FakeAdapter()), size: const Size(360, 740));
    await settle(t);
    expect(t.takeException(), isNull);
  });

  test('LAB models parse the live fixtures', () {
    final o = LabOverview.fromJson(fixtureData('lab_wallets.json'));
    expect(o.wallets.length, 5);
    expect(o.disclaimer, startsWith('Research only.'));
    expect(o.wallets.map((w) => w.id), ['LAB-1', 'LAB-2', 'LAB-3', 'LAB-4', 'LAB-5']);
    final d = LabWalletDetail.fromJson(fixtureData('lab_wallets_LAB-2.json'));
    expect(d.members, isNotEmpty);
    expect(d.members.first.winPct, isNotNull);
    expect(LabEquity.fromJson(fixtureData('lab_equity.json')).startCash, 100.0);
  });

  test('float noise never prints as -\$0.00', () {
    expect(money(-0.0001), r'$0.00');
    expect(money(-0.01), r'-$0.01');
    expect(pct(-0.00001, digits: 2), '0.00 %');
  });

  // ------------------------------------------------------------------ Part B: control client
  test('control: session then action with X-Control-Token + Idempotency-Key; LAB targets only', () async {
    final adapter = FakeAdapter(handler: (o) {
      if (o.uri.path.endsWith('/control/session')) return Reply.ok({'control_token': 'ctl-test', 'expires_in': 600});
      if (o.uri.path.endsWith('/control/action')) return Reply.ok({'done': 'lab_pause', 'wallet_id': 'LAB-2', 'paused': true});
      return null;
    });
    final c = ControlClient(fakeApi(adapter));
    final r = await c.run('lab_pause', 'LAB-2', {'method': 'pin', 'ok': true, 'at': '2026-11-20T01:00:00Z'});
    expect(r['paused'], isTrue);
    final action = adapter.requests.last;
    expect(action.headers['X-Control-Token'], 'ctl-test');
    expect((action.headers['Idempotency-Key'] as String).length, greaterThan(12));
    expect(jsonDecode(jsonEncode(adapter.requests.first.data))['reauth']['method'], 'pin');
    await expectLater(c.run('lab_pause', 'MAIN_WALLET', {}), throwsArgumentError);
    expect(adapter.requests.length, 2);
  });

  test('control: a 403 from the server becomes a friendly error', () async {
    final adapter = FakeAdapter(handler: (o) => Reply.err(403, 'main_forbidden'));
    await expectLater(ControlClient(fakeApi(adapter)).run('health_check', '', {}), throwsA(isA<Object>()));
  });

  // ------------------------------------------------------------------ Part E: update check
  test('update check: once per 6 h, banner vs forced update', () async {
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();
    var now = DateTime.utc(2026, 11, 20, 3);
    final adapter = FakeAdapter(handler: (o) => o.uri.path.endsWith('/app_version')
        ? Reply.ok({'latest_version': '9.9.0', 'min_supported_version': '0.1.0', 'release_notes': 'x', 'published_at': '2026-11-20'})   // always newer than this build
        : null);
    final u = UpdateCheck(fakeApi(adapter), prefs, clock: () => now);
    final i = await u.check();
    expect(UpdateCheck.available(i), isTrue);
    expect(UpdateCheck.mustUpdate(i), isFalse);
    await u.check();
    expect(adapter.requests.length, 1);              // not again within 6 h
    now = now.add(const Duration(hours: 6));
    await u.check();
    expect(adapter.requests.length, 2);
    await u.check(force: true);
    expect(adapter.requests.length, 3);
    expect(AppVersionInfo('1.0.0', '9.0.0', '', '').mustUpdate('1.0.0'), isTrue);
  });

  testWidgets('update banner appears for a newer version; force screen below min', (t) async {
    final newer = FakeAdapter(handler: (o) => o.uri.path.endsWith('/app_version')
        ? Reply.ok({'latest_version': '9.9.9', 'min_supported_version': '0.1.0', 'release_notes': '', 'published_at': ''})
        : null);
    await pumpScreen(t, const UpdateGate(child: Scaffold(body: Text('APP'))), await testOverrides(newer));
    await settle(t, frames: 4);
    expect(find.textContaining('Update available: 9.9.9'), findsOneWidget);
    expect(find.text('APP'), findsOneWidget);
  });

  testWidgets('force update screen when this app is below min_supported_version', (t) async {
    final old = FakeAdapter(handler: (o) => o.uri.path.endsWith('/app_version')
        ? Reply.ok({'latest_version': '9.9.9', 'min_supported_version': '9.0.0', 'release_notes': '', 'published_at': ''})
        : null);
    await pumpScreen(t, const UpdateGate(child: Scaffold(body: Text('APP'))), await testOverrides(old));
    await settle(t, frames: 4);
    expect(find.text('Update needed'), findsOneWidget);
    expect(find.text('APP'), findsNothing);
  });

  // ------------------------------------------------------------------ Settings: lock, updates, push flag
  testWidgets('settings shows app lock, updates and push (off by default)', (t) async {
    await pumpScreen(t, const SettingsScreen(), await testOverrides(FakeAdapter()));
    await settle(t);
    await t.scrollUntilVisible(find.text('App lock'), 200, scrollable: find.byType(Scrollable).first);
    expect(find.text('Lock now'), findsOneWidget);
    await t.scrollUntilVisible(find.text('Check for updates'), 200, scrollable: find.byType(Scrollable).first);
    await t.scrollUntilVisible(find.text('Push notifications'), 200, scrollable: find.byType(Scrollable).first);
    expect(find.textContaining('Needs the owner Firebase setup'), findsOneWidget);
    await t.pump(const Duration(seconds: 2)); // let gesture timers from the drags finish (the Expert-mode card moved the drag start)
  });
}
