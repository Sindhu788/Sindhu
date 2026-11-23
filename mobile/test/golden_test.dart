import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/features/home/home_screen.dart';
import 'package:sindhu/features/lab/lab_screen.dart';
import 'package:sindhu/features/results/results_screen.dart';
import 'package:sindhu/features/wallets/wallets_screen.dart';

import 'support.dart';

/// Golden images of the key screens: dark/light x English/Hinglish. Regenerate with `flutter test --update-goldens test/golden_test.dart`
/// (done on the Linux CI runner, so the pixels are the same every run). Tagged "golden" so they can be skipped locally.
void main() {
  setUpAll(loadFonts);
  final screens = <String, Widget Function()>{
    'home': () => const HomeScreen(),
    'wallets': () => const WalletsScreen(),
    'results': () => const ResultsScreen(),
    'lab': () => const LabScreen(),
  };
  for (final s in screens.entries) {
    for (final b in Brightness.values) {
      for (final loc in const [Locale('en'), Locale('en', 'IN')]) {
        final name = '${s.key}_${b.name}_${loc.countryCode == 'IN' ? 'hinglish' : 'en'}';
        testWidgets('golden $name', (t) async {
          await pumpScreen(t, s.value(), await testOverrides(FakeAdapter()), brightness: b, locale: loc);
          await settle(t);
          await expectLater(find.byType(MaterialApp), matchesGoldenFile('goldens/$name.png'));
        }, tags: ['golden']);
      }
    }
  }
}
