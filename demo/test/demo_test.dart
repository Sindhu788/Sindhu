import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sindhu_demo/guest_code.dart';
import 'package:sindhu_demo/main.dart';
import 'package:sindhu_demo/sample_data.dart';
import 'package:sindhu_demo/sha256.dart';

/// D1-D6: neutral words, synthetic data, guest codes, offline isolation, "Demo - sample data" label, reduced motion.
const banned = ['trade', 'trading', 'crypto', 'coin', 'btc', 'eth', 'wallet', 'profit', 'loss', 'signal', 'strategy', 'buy', 'sell', 'price',
  'market', 'exchange', 'portfolio', 'p&l'];

void main() {
  final now = DateTime.utc(2026, 11, 20, 12);

  test('no banned word in any demo source or asset (D1)', () {
    final hits = <String>[];
    for (final dir in ['lib', 'android/app/src/main']) {
      for (final f in Directory(dir).listSync(recursive: true).whereType<File>()) {
        if (!RegExp(r'\.(dart|xml|kt|json|txt)$').hasMatch(f.path)) continue;
        final t = f.readAsStringSync().toLowerCase();
        for (final w in banned) {
          if (RegExp('(?<![a-z])${RegExp.escape(w)}(?![a-z])').hasMatch(t)) hits.add('${f.path}: $w');
        }
      }
    }
    expect(hits, isEmpty);
  });

  test('offline: no network permission, no server address in the app (D4)', () {
    expect(File('android/app/src/main/AndroidManifest.xml').readAsStringSync().contains('android.permission.INTERNET'), isFalse);
    for (final f in Directory('lib').listSync(recursive: true).whereType<File>()) {
      final t = f.readAsStringSync();
      expect(t.contains('http://') || t.contains('https://') || t.contains('onrender') || t.contains('dart:io'), isFalse, reason: f.path);
    }
    expect(File('pubspec.yaml').readAsStringSync().contains('dio'), isFalse);
  });

  test('synthetic data is deterministic and bounded (D3)', () {
    final a = buildCells(), b = buildCells();
    expect(a.length, 6);
    expect(a.first.experiments.first.scores, b.first.experiments.first.scores);
    for (final c in a) {
      for (final e in c.experiments) {
        expect(e.scores.every((v) => v >= 5 && v <= 95), isTrue);
      }
    }
  });

  test('sha256 + hmac match published test vectors', () {
    String hex(List<int> b) => b.map((x) => x.toRadixString(16).padLeft(2, '0')).join();
    expect(hex(sha256('abc'.codeUnits)), 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad');
    expect(hex(sha256(<int>[])), 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855');
    // RFC 4231 test case 2
    expect(hex(hmacSha256('Jefe'.codeUnits, 'what do ya want for nothing?'.codeUnits)),
        '5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843');
  });

  group('guest codes (D5, offline)', () {
    test('valid code opens, slot and expiry decoded', () {
      final code = makeCode(1, now.add(const Duration(hours: 1)));
      final p = verifyCode(code, now: now);
      expect(p.slot, 'G2');
      expect(p.expiresAt.difference(now).inMinutes, 60);
      expect(verifyCode(code.toLowerCase().replaceAll('-', ' '), now: now).slot, 'G2');
    });
    test('tampered, expired, too long and malformed codes are refused', () {
      final code = makeCode(0, now.add(const Duration(hours: 2)));
      final bad = (code[0] == 'A' ? 'B' : 'A') + code.substring(1);
      expect(() => verifyCode(bad, now: now), throwsA(CodeProblem.signature));
      expect(() => verifyCode(code, now: now.add(const Duration(hours: 3))), throwsA(CodeProblem.expired));
      expect(() => verifyCode(makeCode(0, now.add(const Duration(hours: 100))), now: now), throwsA(CodeProblem.tooLong));
      expect(() => verifyCode('abc', now: now), throwsA(CodeProblem.format));
    });
    test('matches a code made by the server (same key, same layout)', () {
      // made by the server: paper_trading/demo_guests.make_code(2, 2026-11-20 13:00 UTC)
      const server = 'AIDR-X3CK-UDRG-J4BH';
      expect(makeCode(2, DateTime.utc(2026, 11, 20, 13)), server);
      final p = verifyCode(server, now: now);
      expect(p.slot, 'G3');
      expect(p.expiresAt, DateTime.utc(2026, 11, 20, 13));
    });
  });

  testWidgets('gate -> home with the demo label on every screen; reduced motion is static', (t) async {
    SharedPreferences.setMockInitialValues({});
    final prefs = await SharedPreferences.getInstance();
    await t.pumpWidget(MediaQuery(data: const MediaQueryData(disableAnimations: true), child: DemoApp(prefs: prefs, now: () => now)));
    expect(find.text(demoLabel), findsOneWidget);
    await t.enterText(find.byType(TextField), 'wrong');
    await t.tap(find.text('Open demo'));
    await t.pump();
    expect(find.textContaining('16-character'), findsOneWidget);
    await t.enterText(find.byType(TextField), makeCode(0, now.add(const Duration(hours: 1))));
    await t.tap(find.text('Open demo'));
    await t.pump(const Duration(milliseconds: 500));
    expect(find.text('Overview'), findsOneWidget);
    expect(find.text(demoLabel), findsOneWidget);
    await t.tap(find.text('Cells'));
    await t.pump(const Duration(milliseconds: 500));
    expect(find.textContaining('Cell Aurora'), findsOneWidget);
    await t.tap(find.text('About'));
    await t.pump(const Duration(milliseconds: 500));
    expect(find.textContaining('Guest G1'), findsOneWidget);
    expect(prefs.getString('code'), isNotNull);
  });
}
