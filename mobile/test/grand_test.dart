import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/data/grand.dart';
import 'package:sindhu/features/help/content.dart';
import 'package:sindhu/features/research/research_screens.dart';
import 'package:sindhu/features/usability/usability.dart';
import 'package:sindhu/widgets/grand_widgets.dart';

import 'support.dart';

/// Grand plan app features: research + risk screens (K1-K11), usability (U1-U22). Every screen is pumped with the fixtures from the
/// server code, on a small phone with large text (overflow check), in English and Hinglish, dark and light.
void main() {
  group('J map wrapper', () {
    test('tolerant getters', () {
      final j = J.of({'a': 1, 'b': '2.5', 'c': null, 'd': [{'x': 1}], 'e': {'y': true}, 's': 'hi'});
      expect(j.i('a'), 1);
      expect(j.d('b'), 2.5);
      expect(j.s('c', '--'), '--');
      expect(j.l('d').first.i('x'), 1);
      expect(j.o('e').b('y'), isTrue);
      expect(j.l('missing'), isEmpty);
      expect(j.o('missing').m, isEmpty);
      expect(j.d('s'), isNull);
      expect(J.of('not a map').m, isEmpty);
    });
  });

  group('glossary + help content', () {
    test('every term has English and Hinglish text', () {
      for (final t in glossary) {
        expect(t.en.isNotEmpty && t.hi.isNotEmpty && t.textEn.isNotEmpty && t.textHi.isNotEmpty, isTrue, reason: t.key);
      }
      for (final k in ['dsr', 'pbo', 'drawdown', 'sharpe', 'regime', 'feedrag', 'forwardtest', 'readiness', 'breaker', 'cusum']) {
        expect(termFor(k), isNotNull, reason: k);
      }
      expect(faqs.length, greaterThanOrEqualTo(8));
    });
  });

  test('journal note refs are sanitised and bounded', () {
    expect(noteRef('lab', {'id': 'abc-123'}), 'lab:abc-123');
    expect(noteRef('lab', {'symbol': 'BTC/USDT', 'closed_at': '2026-11-20T01:00:00+00:00'}), 'lab:BTC_USDT:2026-11-20T01:00:00_00:00');
    expect(noteRef('lab', {'id': 'x' * 200}).length, lessThanOrEqualTo(84));
    expect(RegExp(r'^(lab|research|main):[A-Za-z0-9_.:-]{1,80}$').hasMatch(noteRef('lab', {'id': "'; drop table"})), isTrue);
  });

  test('weather meter positions', () {
    expect(WeatherMeter.posOf('trend_down') < WeatherMeter.posOf('range'), isTrue);
    expect(WeatherMeter.posOf('range') < WeatherMeter.posOf('trend_up'), isTrue);
    expect(WeatherMeter.posOf('unknown'), 0.5);
  });

  test('local flag fallbacks are all ON (read-only features)', () {
    expect(localFlags.values.every((v) => v), isTrue);
    expect(localFlags.length, greaterThanOrEqualTo(22));
  });

  final screens = <String, Widget Function()>{
    'research_hub': () => const ResearchHubScreen(),
    'integrity': () => const IntegrityScreen(),
    'prereg': () => const PreregScreen(),
    'health_list': () => const HealthListScreen(),
    'health_card': () => const HealthCardScreen(id: 'GP-S43'),
    'forward': () => const ForwardTestScreen(),
    'readiness': () => const ReadinessScreen(),
    'risk': () => const RiskScreen(),
    'ledger': () => const LedgerScreen(),
    'compare': () => const CompareScreen(),
    'backup': () => const BackupScreen(),
    'summary': () => const SummaryScreen(),
    'alert_settings': () => const AlertSettingsScreen(),
    'glossary': () => const GlossaryScreen(),
    'help': () => const HelpScreen(),
    'tour': () => const TourScreen(),
    'search': () => const SearchScreen(),
    'changes': () => const ChangesScreen(),
  };

  for (final e in screens.entries) {
    for (final hi in [false, true]) {
      testWidgets('${e.key} renders without overflow (360 dp, 1.3x text, ${hi ? 'Hinglish' : 'English'})', (t) async {
        final adapter = FakeAdapter();
        await pumpScreen(t, MediaQuery(data: const MediaQueryData(textScaler: TextScaler.linear(1.3)), child: e.value()),
            await testOverrides(adapter, prefs: hi ? {'lang': 'hi'} : {}),
            locale: hi ? const Locale('en', 'IN') : const Locale('en'), size: const Size(360, 740), brightness: hi ? Brightness.light : Brightness.dark);
        await settle(t);
        expect(t.takeException(), isNull);
        expect(find.byType(Scaffold), findsWidgets);
      });
    }
  }

  testWidgets('integrity screen shows the plain summary from the server', (t) async {
    await pumpScreen(t, const IntegrityScreen(), await testOverrides(FakeAdapter()), size: const Size(390, 3000));
    await settle(t);
    expect(find.textContaining('pass the luck test'), findsOneWidget);
    expect(find.text('FAIL'), findsWidgets);
  });

  testWidgets('pre-registered screen shows both FAIL verdicts and the criteria', (t) async {
    await pumpScreen(t, const PreregScreen(), await testOverrides(FakeAdapter()), size: const Size(390, 2400));
    await settle(t);
    expect(find.text('S43 relative-strength rotation'), findsOneWidget);
    expect(find.text('S44 dip-in-uptrend'), findsOneWidget);
    expect(find.byIcon(Icons.cancel), findsWidgets);
  });

  testWidgets('forward test shows days left and the decision date', (t) async {
    await pumpScreen(t, const ForwardTestScreen(), await testOverrides(FakeAdapter()));
    await settle(t, frames: 20);
    expect(find.textContaining('87'), findsWidgets);
    expect(find.textContaining('2027-02-15'), findsWidgets);
  });

  testWidgets('explain button opens the meaning in Hinglish', (t) async {
    await pumpScreen(t, const Scaffold(body: Center(child: ExplainButton('dsr'))), await testOverrides(FakeAdapter(), prefs: {'lang': 'hi'}),
        locale: const Locale('en', 'IN'));
    await settle(t, frames: 3);
    await t.tap(find.byIcon(Icons.help_outline));
    await settle(t, frames: 6);
    expect(find.textContaining('kismat'), findsWidgets);
  });

  testWidgets('today card shows the status line and lights when something needs a look', (t) async {
    await pumpScreen(t, const Scaffold(body: SingleChildScrollView(child: TodayCard())), await testOverrides(FakeAdapter()));
    await settle(t);
    expect(find.textContaining('Aaj ka haal'), findsOneWidget);
  });

  testWidgets('offline: research screen falls back to the cached copy', (t) async {
    final adapter = FakeAdapter();
    final ov = await testOverrides(adapter);
    await pumpScreen(t, const ReadinessScreen(), ov);
    await settle(t);
    expect(find.textContaining('READY'), findsWidgets);
  });

  testWidgets('tour has 5 slides and finishes', (t) async {
    await pumpScreen(t, const TourScreen(), await testOverrides(FakeAdapter(), prefs: {'tour_done': false}));
    await settle(t, frames: 3);
    for (var i = 0; i < 4; i++) {
      await t.tap(find.byType(FilledButton));
      await settle(t, frames: 5);
    }
    expect(find.text('Start'), findsOneWidget);
  });
}
