import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/features/home/home_screen.dart';
import 'package:sindhu/core/app_lock.dart';
import 'package:sindhu/features/journal/journal_screen.dart';
import 'package:sindhu/features/lab/lab_screen.dart';
import 'package:sindhu/features/lab/lab_wallets_screen.dart';
import 'package:sindhu/features/lock/lock_screen.dart';
import 'package:sindhu/features/more/more_screens.dart';
import 'package:sindhu/features/pairing/pairing_screen.dart';
import 'package:sindhu/features/research/research_screens.dart';
import 'package:sindhu/features/usability/usability.dart';
import 'package:sindhu/features/results/results_screen.dart';
import 'package:sindhu/features/school/school_screen.dart';
import 'package:sindhu/features/splash/splash_screen.dart';
import 'package:sindhu/features/wallets/wallets_screen.dart';
import 'package:sindhu/widgets/update_banner.dart';

import 'package:sindhu/features/ggm/ggm_screens.dart';
import 'support.dart';

/// Screenshots of EVERY screen in dark + light and English + Hinglish (UI review kit, docs/UI_REVIEW.md), rendered on the CI
/// runner from the live-API fixtures (no tokens or secrets appear: the fixtures hold none). Names: NN_screen_theme_lang.png.
/// Written with --update-goldens into test/screenshots/ and uploaded as the "goldens-and-screenshots" artifact.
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
    '18_lab_wallets': () => const LabWalletsScreen(),
    '19_lab_wallet_detail': () => const LabWalletDetailScreen(id: 'LAB-2'),
    '20_app_lock': () => const LockGate(child: Scaffold()),
    '21_set_pin': () => const LockGate(child: Scaffold()),
    '22_update_needed': () => const ForceUpdateView(latest: '1.0.0', minSupported: '1.0.0'),
    // Grand plan (v1.1.0)
    '23_research_hub': () => const ResearchHubScreen(),
    '24_integrity': () => const IntegrityScreen(),
    '25_prereg_s43_s44': () => const PreregScreen(),
    '26_health_card': () => const HealthCardScreen(id: 'GP-S43'),
    '27_forward_test': () => const ForwardTestScreen(),
    '28_readiness': () => const ReadinessScreen(),
    '29_risk': () => const RiskScreen(),
    '30_ledger': () => const LedgerScreen(),
    '31_compare': () => const CompareScreen(),
    '32_summary': () => const SummaryScreen(),
    '33_alert_settings': () => const AlertSettingsScreen(),
    '34_glossary': () => const GlossaryScreen(),
    '35_help': () => const HelpScreen(),
    '36_tour': () => const TourScreen(),
    '37_backup': () => const BackupScreen(),
    // GGM Phase 4 (v1.2.0)
    '38_ggm_home_cards': () => const Scaffold(body: SingleChildScrollView(padding: EdgeInsets.all(16), child: Column(children: [EdgeCard(), PerfStrip()]))),
    '39_scorecard': () => const ScorecardScreen(),
    '40_leaderboard': () => const LeaderboardScreen(),
    '41_heatmap': () => const HeatmapScreen(),
    '42_alerts_errors': () => const GgmAlertsScreen(),
    '43_trade_replay': () => const TradeReplayScreen(id: 'LW-fixture01'),
    '44_custom_lab': () => const CustomLabScreen(),
    '45_new_custom_lab': () => const NewCustomLabScreen(),
    '46_lab_strategies': () => const GgmLabDetailScreen(id: 'LAB-c0ffee01'),
    '47_devices': () => const DevicesScreen(),
  };
  for (final s in screens.entries) {
    for (final b in const [Brightness.dark, Brightness.light]) {
      for (final loc in const [Locale('en'), Locale('en', 'IN')]) {
        final name = '${s.key}_${b == Brightness.dark ? 'dark' : 'light'}_${loc.countryCode == 'IN' ? 'hinglish' : 'english'}';
        testWidgets('screenshot $name', (t) async {
          final splash = s.key == '01_splash';
          // splash is captured while the server is still waking (it navigates with the app router once awake; no router here)
          final adapter = FakeAdapter(delay: splash ? const Duration(seconds: 30) : Duration.zero);
          final store = MemoryLockStore();
          if (s.key == '20_app_lock') {
            store.m['salt'] = 'screenshot';
            store.m['hash'] = hashPin('000000', 'screenshot', rounds: 10);
          }
          await pumpScreen(t, s.value(), await testOverrides(adapter, lockStore: store), brightness: b, locale: loc, size: const Size(412, 915));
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
}
