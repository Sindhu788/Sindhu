import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../features/ggm/ggm_screens.dart';
import '../features/home/home_screen.dart';
import '../features/journal/journal_screen.dart';
import '../features/lab/lab_screen.dart';
import '../features/lab/lab_wallets_screen.dart';
import '../features/more/more_screens.dart';
import '../features/pairing/pairing_screen.dart';
import '../features/research/research_screens.dart';
import '../features/results/results_screen.dart';
import '../features/school/school_screen.dart';
import '../features/splash/splash_screen.dart';
import '../features/usability/usability.dart';
import '../features/wallets/wallets_screen.dart';
import '../l10n/app_localizations.dart';
import '../widgets/common.dart';
import '../widgets/update_banner.dart';
import 'providers.dart';

/// Bottom navigation (5): Home · Wallets · Results · Lab · More. Each tab keeps its own back stack (StatefulShellRoute);
/// off-screen tabs are kept alive but their animations pause (TickerMode). Deep links: `sindhu://app/PATH` maps to the same paths.
GoRouter buildRouter(Ref ref) {
  final router = GoRouter(
    initialLocation: '/',
    routes: [
      GoRoute(path: '/', builder: (_, __) => const SplashScreen()),
      GoRoute(path: '/pair', builder: (_, __) => const PairingScreen()),
      GoRoute(path: '/tour', builder: (_, __) => const TourScreen()),
      GoRoute(path: '/search', builder: (_, __) => const SearchScreen()),
      GoRoute(path: '/changes', builder: (_, __) => const ChangesScreen()),
      GoRoute(path: '/replay/:id', builder: (_, s) => TradeReplayScreen(id: s.pathParameters['id']!)),
      StatefulShellRoute.indexedStack(
        builder: (context, state, shell) => _Shell(shell: shell),
        branches: [
          StatefulShellBranch(routes: [GoRoute(path: '/home', builder: (_, __) => const HomeScreen())]),
          StatefulShellBranch(routes: [
            GoRoute(path: '/wallets', builder: (_, __) => const WalletsScreen(), routes: [
              GoRoute(path: ':id', builder: (_, s) => WalletDetailScreen(id: s.pathParameters['id']!)),
            ]),
          ]),
          StatefulShellBranch(routes: [
            GoRoute(path: '/results', builder: (_, __) => const ResultsScreen(), routes: [
              GoRoute(path: 'group/:status', builder: (_, s) => GroupDetailScreen(status: s.pathParameters['status']!)),
              GoRoute(path: 'names', builder: (_, __) => const NamesScreen()),
            ]),
            // Grand plan: research integrity, pre-registered strategies, health cards, forward test, readiness, risk, ledger, compare
            GoRoute(path: '/research', builder: (_, __) => const ResearchHubScreen(), routes: [
              GoRoute(path: 'integrity', builder: (_, __) => const IntegrityScreen()),
              GoRoute(path: 'prereg', builder: (_, __) => const PreregScreen()),
              GoRoute(path: 'health', builder: (_, __) => const HealthListScreen(), routes: [
                GoRoute(path: ':id', builder: (_, s) => HealthCardScreen(id: s.pathParameters['id']!)),
              ]),
              GoRoute(path: 'forward', builder: (_, __) => const ForwardTestScreen()),
              GoRoute(path: 'readiness', builder: (_, __) => const ReadinessScreen()),
              GoRoute(path: 'risk', builder: (_, __) => const RiskScreen()),
              GoRoute(path: 'ledger', builder: (_, __) => const LedgerScreen()),
              GoRoute(path: 'scorecard', builder: (_, __) => const ScorecardScreen()),
              GoRoute(path: 'leaderboard', builder: (_, __) => const LeaderboardScreen()),
              GoRoute(path: 'heatmap', builder: (_, __) => const HeatmapScreen()),
              GoRoute(path: 'compare', builder: (_, s) => CompareScreen(a: s.uri.queryParameters['a'] ?? 'LAB-1', b: s.uri.queryParameters['b'] ?? 'LAB-2')),
            ]),
          ]),
          StatefulShellBranch(routes: [
            GoRoute(path: '/lab', builder: (_, __) => const LabScreen(), routes: [
              GoRoute(path: 'wallets', builder: (_, __) => const LabWalletsScreen(), routes: [
                GoRoute(path: ':id', builder: (_, s) => LabWalletDetailScreen(id: s.pathParameters['id']!), routes: [
                  GoRoute(path: 'strategies', builder: (_, s) => GgmLabDetailScreen(id: s.pathParameters['id']!)),
                ]),
              ]),
              GoRoute(path: 'custom', builder: (_, __) => const CustomLabScreen(), routes: [
                GoRoute(path: 'new', builder: (_, __) => const NewCustomLabScreen()),
                GoRoute(path: ':id', builder: (_, s) => GgmLabDetailScreen(id: s.pathParameters['id']!)),
              ]),
            ]),
          ]),
          StatefulShellBranch(routes: [
            GoRoute(path: '/more', builder: (_, __) => const MoreScreen(), routes: [
              GoRoute(path: 'school', builder: (_, __) => const SchoolScreen(), routes: [
                GoRoute(path: ':i', builder: (_, s) => SchoolUnitScreen(index: int.tryParse(s.pathParameters['i']!) ?? 0)),
              ]),
              GoRoute(path: 'health', builder: (_, __) => const HealthScreen()),
              GoRoute(path: 'alerts', builder: (_, __) => const AlertsScreen()),
              GoRoute(path: 'journal', builder: (_, __) => const JournalScreen()),
              GoRoute(path: 'settings', builder: (_, __) => const SettingsScreen()),
              GoRoute(path: 'about', builder: (_, __) => const AboutScreen()),
              GoRoute(path: 'summary', builder: (_, __) => const SummaryScreen()),
              GoRoute(path: 'glossary', builder: (_, __) => const GlossaryScreen()),
              GoRoute(path: 'help', builder: (_, __) => const HelpScreen()),
              GoRoute(path: 'alert-settings', builder: (_, __) => const AlertSettingsScreen()),
              GoRoute(path: 'backup', builder: (_, __) => const BackupScreen()),
              GoRoute(path: 'ggm-alerts', builder: (_, __) => const GgmAlertsScreen()),
              GoRoute(path: 'devices', builder: (_, __) => const DevicesScreen()),
            ]),
          ]),
        ],
      ),
    ],
  );
  // Server says "not paired any more" (revoked / refresh failed): clean re-pair flow.
  ref.listen<int>(unpairedTickProvider, (_, __) async {
    await ref.read(apiProvider).forget();
    router.go('/pair');
  });
  return router;
}

final routerProvider = Provider<GoRouter>(buildRouter);

class _Shell extends StatelessWidget {
  const _Shell({required this.shell});
  final StatefulNavigationShell shell;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Scaffold(
      body: UpdateGate(child: shell),
      bottomNavigationBar: NavigationBar(
        selectedIndex: shell.currentIndex,
        onDestinationSelected: (i) {
          tapHaptic();
          shell.goBranch(i, initialLocation: i == shell.currentIndex);
        },
        destinations: [
          NavigationDestination(icon: const Icon(Icons.home_outlined), selectedIcon: const Icon(Icons.home), label: l.navHome),
          NavigationDestination(icon: const Icon(Icons.account_balance_wallet_outlined), selectedIcon: const Icon(Icons.account_balance_wallet), label: l.navWallets),
          NavigationDestination(icon: const Icon(Icons.fact_check_outlined), selectedIcon: const Icon(Icons.fact_check), label: l.navResults),
          NavigationDestination(icon: const Icon(Icons.science_outlined), selectedIcon: const Icon(Icons.science), label: l.navLab),
          NavigationDestination(icon: const Icon(Icons.more_horiz), label: l.navMore),
        ],
      ),
    );
  }
}
