import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/core/cache.dart';
import 'package:sindhu/core/errors.dart';
import 'package:sindhu/data/models.dart';
import 'package:sindhu/widgets/charts.dart';

import 'support.dart';

void main() {
  group('contract: models parse the live API answers', () {
    test('home', () {
      final h = HomeData.fromJson(fixtureData('home.json'));
      expect(h.state, isNotEmpty);
      expect(h.equity, 100.0);
      expect(h.epoch, 2);
      expect(h.feed, isNotEmpty);
      expect(h.engineRunning, isTrue);
    });
    test('wallets + MAIN detail: numbers equal the API (same as web)', () {
      final raw = fixtureData('wallets.json');
      final w = WalletsData.fromJson(raw);
      final m = (raw['main'] as List).first as Map<String, dynamic>;
      expect(w.main.single.id, 'MAIN_WALLET');
      expect(w.main.single.cash, (m['cash'] as num).toDouble());
      expect(w.main.single.equity, (m['equity'] as num).toDouble());
      final d = WalletDetail.fromJson(fixtureData('wallets_MAIN_WALLET.json'));
      expect(d.curve, isNotEmpty);
      expect(d.curve.first.v, 100.0);
      expect(d.whyNot.values.fold<int>(0, (a, b) => a + b), greaterThan(0));
    });
    test('journal', () {
      final p = Page.fromJson(fixtureData('journal.json'), JournalItem.new);
      expect(p.items, isNotEmpty);
      expect(p.items.first.gates, isNotEmpty);
      expect(p.items.first.reason, isNotEmpty);
    });
    test('results', () {
      final r = ResultsData.fromJson(fixtureData('results.json'));
      expect(r.groups, isNotEmpty);
      expect(r.verdictCounts.values.fold<int>(0, (a, b) => a + b), r.groups.fold<int>(0, (a, g) => a + g.strategies.length));
      expect(r.nameToCode['ST1'], 'ST-PB4H');
      expect(r.whyCash, isNotEmpty);
    });
    test('portfolio lab', () {
      final l = LabData.fromJson(fixtureData('portfolio-lab.json'));
      expect(l.accounts.keys, containsAll(['SAVT:1000', 'BTCBH:1000']));
      expect(l.decisionDate, '2027-02-15');
      expect(l.daysLeft(DateTime.utc(2026, 11, 19)), 88);
      expect(l.criteria, isNotEmpty);
    });
    test('school (large payload)', () {
      final s = SchoolData.fromJson(fixtureData('school.json'));
      expect(s.units, isNotEmpty);
      expect(s.units.first.trades, greaterThan(0));
    });
    test('health + me + meta', () {
      final h = HealthData.fromJson(fixtureData('system_health.json'));
      expect(h.tracker, '2026-11-19');
      expect(h.checks, isNotEmpty);
      expect(Me.fromJson(fixtureData('me.json')).scopes, ['read']);
      expect(Meta.fromJson(fixtureData('meta.json')).minVersion, '0.1.0');
    });
  });

  test('version compare', () {
    expect(versionLess('0.1.0', '0.2.0'), isTrue);
    expect(versionLess('0.10.0', '0.9.9'), isFalse);
    expect(versionLess('0.2.0', '0.2.0'), isFalse);
  });

  test('chart range clipping keeps exact API values', () {
    final pts = [for (var i = 0; i < 100; i++) Point(DateTime.utc(2026, 1, 1).add(Duration(days: i)), i * 1.5)];
    expect(clipRange(pts, ChartRange.all), same(pts));
    final w = clipRange(pts, ChartRange.d7);
    expect(w.length, 8);
    expect(w.last.v, 148.5);
    expect(clipRange(pts, ChartRange.m1).first.v, pts[69].v);
  });

  test('error mapping', () {
    expect(AppError.fromStatus(401, 'unauthorized').kind, ErrorKind.auth);
    expect(AppError.fromStatus(429, 'locked').kind, ErrorKind.locked);
    expect(AppError.fromStatus(429, 'rate_limited').kind, ErrorKind.rateLimited);
    expect(AppError.fromStatus(503, null).retryable, isTrue);
    expect(AppError.fromStatus(0, null).kind, ErrorKind.network);
  });

  test('English and Hinglish ARB files have the same keys and placeholders', () {
    final en = jsonDecode(File('lib/l10n/app_en.arb').readAsStringSync()) as Map<String, dynamic>;
    final hi = jsonDecode(File('lib/l10n/app_en_IN.arb').readAsStringSync()) as Map<String, dynamic>;
    final ek = en.keys.where((k) => !k.startsWith('@')).toSet(), hk = hi.keys.where((k) => !k.startsWith('@')).toSet();
    expect(hk, ek);
    for (final k in ek) {
      final ph = RegExp(r'\{(\w+)\}');
      expect(ph.allMatches(hi[k] as String).map((m) => m.group(1)).toSet(), ph.allMatches(en[k] as String).map((m) => m.group(1)).toSet(), reason: k);
    }
  });

  test('memory cache round trip', () async {
    final c = MemoryApiCache();
    await c.put('/x', '{}', '"e1"', DateTime.utc(2026));
    expect(c.get('/x')!.etag, '"e1"');
    await c.clear();
    expect(c.get('/x'), isNull);
  });
}
