import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/features/home/home_screen.dart';
import 'package:sindhu/features/journal/journal_screen.dart';
import 'package:sindhu/features/lab/lab_screen.dart';
import 'package:sindhu/features/more/more_screens.dart';
import 'package:sindhu/features/pairing/pairing_screen.dart';
import 'package:sindhu/features/results/results_screen.dart';
import 'package:sindhu/features/school/school_screen.dart';
import 'package:sindhu/features/splash/splash_screen.dart';
import 'package:sindhu/features/wallets/wallets_screen.dart';

import 'support.dart';

/// Book screenshots of EVERY screen (dark theme, English + Hinglish), rendered on the CI runner from the live-API fixtures
/// (no tokens or secrets appear: the fixtures hold none). Written with --update-goldens into test/screenshots/ and uploaded
/// as the "screenshots" artifact -> docs/book_assets/mobile/.
void main() {
  setUpAll(loadFonts);
  final screens = <String, Widget Function()>{
    '01_splash': () => const SplashScreen(),
    '02_pairing': () => const PairingScreen(),
    '03_home': () => const HomeScreen(),
    '04_wallets': () => const WalletsScreen(),
    '05_wallet_detail': () => const WalletDetailScreen(id: 'MAIN_WALLET'),
    '06_results': () => const ResultsScreen(),
    '07_results_group': () => const GroupDetailScreen(status: 'inactive'),
    '08_name_code': () => const NamesScreen(),
    '09_lab': () => const LabScreen(),
    '10_more': () => const MoreScreen(),
    '11_school': () => const SchoolScreen(),
    '12_school_unit': () => const SchoolUnitScreen(index: 0),
    '13_health': () => const HealthScreen(),
    '14_alerts': () => const AlertsScreen(),
    '15_journal': () => const JournalScreen(),
    '16_settings': () => const SettingsScreen(),
    '17_about': () => const AboutScreen(),
  };
  for (final s in screens.entries) {
    for (final loc in const [Locale('en'), Locale('en', 'IN')]) {
      final name = '${s.key}_${loc.countryCode == 'IN' ? 'hinglish' : 'english'}';
      testWidgets('screenshot $name', (t) async {
        final splash = s.key == '01_splash';
        // splash is captured while the server is still waking (it navigates with the app router once awake; no router here)
        final adapter = FakeAdapter(delay: splash ? const Duration(seconds: 30) : Duration.zero);
        await pumpScreen(t, s.value(), await testOverrides(adapter), locale: loc, size: const Size(412, 915));
        await settle(t, frames: splash ? 3 : 15);
        await expectLater(find.byType(MaterialApp), matchesGoldenFile('screenshots/$name.png'));
        if (splash) {
          await t.pumpWidget(const SizedBox()); // dispose first: the splash must not navigate (no router in this test)
          await t.pump(const Duration(seconds: 31)); // let the slow fake request finish so no timer is left pending
        }
      }, tags: ['golden']);
    }
  }
}
