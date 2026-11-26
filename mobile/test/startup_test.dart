import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/core/app_lock.dart';
import 'package:sindhu/core/errors.dart';
import 'package:sindhu/core/startup.dart';

import 'support.dart';

/// A phone whose secure storage never answers (the "stuck forever" suspect on some devices).
class _HangingTokens extends FakeTokens {
  @override
  Future<String?> access() => Completer<String?>().future;
}

/// A phone whose secure storage answers, but late. It already holds a PIN.
class _SlowLockStore implements LockStore {
  final Map<String, String> data = {'hash': 'stored-hash', 'salt': 's'};
  @override
  Future<String?> read(String k) => Future<String?>.delayed(const Duration(milliseconds: 60), () => data[k]);
  @override
  Future<void> write(String k, String v) async => data[k] = v;
  @override
  Future<void> delete(String k) async => data.remove(k);
}

class _HangingLockStore implements LockStore {
  @override
  Future<String?> read(String k) => Completer<String?>().future;
  @override
  Future<void> write(String k, String v) async {}
  @override
  Future<void> delete(String k) async {}
}

void main() {
  group('startup limits (P5-CI)', () {
    test('the budget is what the owner asked for: network <= 8 s, splash <= 3 s', () {
      expect(StartupLimits.networkTimeout, lessThanOrEqualTo(const Duration(seconds: 8)));
      expect(StartupLimits.splashMax, lessThanOrEqualTo(const Duration(seconds: 3)));
      expect(StartupLimits.storageTimeout, lessThan(StartupLimits.splashMax));
    });

    test('withDeadline: fast task keeps its value, slow task and thrown task fall back', () async {
      expect(await withDeadline<int>(() async => 7, const Duration(seconds: 1), -1), 7);
      final sw = Stopwatch()..start();
      expect(await withDeadline<int>(() => Completer<int>().future, const Duration(milliseconds: 80), -1), -1);
      expect(sw.elapsedMilliseconds, lessThan(1000));
      expect(await withDeadline<int>(() async => throw StateError('x'), const Duration(seconds: 1), -2), -2);
    });

    test('lateTokenAnswer: a slow store that finally has a token counts, an empty, failing or silent store does not', () async {
      final slow = Future<String?>.delayed(const Duration(milliseconds: 60), () => 'tok');
      expect(await lateTokenAnswer(slow, limit: const Duration(seconds: 1)), isTrue);
      expect(await lateTokenAnswer(Future<String?>.value(null), limit: const Duration(seconds: 1)), isFalse);
      expect(await lateTokenAnswer(Future<String?>.error(StateError('x')), limit: const Duration(seconds: 1)), isFalse);
      expect(await lateTokenAnswer(Completer<String?>().future, limit: const Duration(milliseconds: 80)), isFalse);
    });

    test('decideTarget: only a confirmed token goes Home; unknown or missing goes to pairing', () {
      expect(decideTarget(paired: true), StartTarget.home);
      expect(decideTarget(paired: false), StartTarget.pair);
      expect(decideTarget(paired: null), StartTarget.pair);
    });
  });

  group('network calls at start', () {
    test('ping gives up at the timeout instead of waiting for a slow server', () async {
      final api = fakeApi(FakeAdapter(delay: const Duration(seconds: 5)));
      final sw = Stopwatch()..start();
      await expectLater(api.ping(timeout: const Duration(milliseconds: 150)), throwsA(isA<AppError>().having((e) => e.kind, 'kind', ErrorKind.network)));
      expect(sw.elapsedMilliseconds, lessThan(2000));
    });

    test('ping does not use the offline cache (a cached /meta must not make a dead server look awake)', () async {
      final api = fakeApi(FakeAdapter(network: false));
      await expectLater(api.ping(timeout: const Duration(seconds: 1)), throwsA(isA<AppError>()));
    });

    test('a call with a timeout is not retried; an ordinary call still is (1 + 3 tries)', () async {
      final a = FakeAdapter(network: false);
      final api = fakeApi(a);
      await expectLater(api.get('/flags', timeout: const Duration(seconds: 1)), throwsA(isA<AppError>()));
      expect(a.requests.length, 1);
      a.requests.clear();
      await expectLater(api.get('/flags'), throwsA(isA<AppError>()));
      expect(a.requests.length, 4);
    });

    test('a token store that never answers cannot freeze a request (2 s, then it goes without a token)', () async {
      final a = FakeAdapter();
      final api = fakeApi(a, tokens: _HangingTokens());
      final sw = Stopwatch()..start();
      final r = await api.get('/meta');
      expect(r.data, isNotEmpty);
      expect(sw.elapsed, lessThan(const Duration(seconds: 5)));
      expect(a.requests.last.headers.containsKey('Authorization'), isFalse);
    });
  });

  group('server status in the background', () {
    test('awake when the server answers', () async {
      final s = ServerStatus(fakeApi(FakeAdapter()), step: const Duration(milliseconds: 20), maxSeconds: 5);
      s.start();
      await Future<void>.delayed(const Duration(milliseconds: 300));
      expect(s.state, ServerState.awake);
      s.dispose();
    });

    test('waking while it does not answer, offline after the limit, and "try again" starts over', () async {
      final a = FakeAdapter(network: false);
      final s = ServerStatus(fakeApi(a), step: const Duration(hours: 1), maxSeconds: 5);
      s.start();
      await Future<void>.delayed(const Duration(milliseconds: 300));
      expect(s.state, ServerState.waking);
      s.dispose();

      final off = ServerStatus(fakeApi(a), step: const Duration(milliseconds: 10), maxSeconds: 0);
      off.start();
      await Future<void>.delayed(const Duration(milliseconds: 300));
      expect(off.state, ServerState.offline);
      a.network = true;
      off.retry();
      await Future<void>.delayed(const Duration(milliseconds: 300));
      expect(off.state, ServerState.awake);
      off.dispose();
    });
  });

  test('app lock: a slow store that holds a PIN asks for that PIN, not for a new one, and is never overwritten', () async {
    final store = _SlowLockStore();
    final c = LockController(store, FakeBiometric(), readLimit: const Duration(seconds: 2));
    await c.load();
    expect(c.state.hasPin, isTrue);
    expect(c.state.locked, isTrue);
    c.dispose();
    // even if the screen asked for a new PIN because the first read gave up, the stored one stays
    final again = LockController(store, FakeBiometric(), readLimit: const Duration(seconds: 2));
    await again.setPin('123456');
    expect(store.data['hash'], 'stored-hash');
    expect(again.state.hasPin, isTrue);
    expect(again.state.locked, isTrue);
    again.dispose();
  });

  test('app lock: secure storage that never answers leaves the lock "ready" after its limit instead of covered forever', () async {
    final c = LockController(_HangingLockStore(), FakeBiometric(), readLimit: const Duration(milliseconds: 80));
    expect(c.state.ready, isFalse);
    await c.load();
    expect(c.state.ready, isTrue);
    expect(c.state.locked, isTrue);
    c.dispose();
  });
}
