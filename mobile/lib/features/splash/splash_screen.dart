import 'package:flutter/foundation.dart' show debugPrint, kDebugMode;
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/startup.dart';
import '../../core/theme.dart';
import '../../l10n/app_localizations.dart';

/// Splash: logo for a moment, then straight to Home (already paired) or the pairing screen. It never waits for the server:
/// the server wake-up (free plan, can take a minute) runs in the background and is shown calmly on the pairing screen / Home.
/// Limits (core/startup.dart): the splash ends after at most 3 s; reading the phone's token store gives up after 2 s.
class SplashScreen extends ConsumerStatefulWidget {
  const SplashScreen({super.key});
  @override
  ConsumerState<SplashScreen> createState() => _SplashState();
}

class _SplashState extends ConsumerState<SplashScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _start());
  }

  Future<void> _start() async {
    final sw = Stopwatch()..start();
    ref.read(serverStatusProvider.notifier).start(); // background only: never holds the splash
    final router = GoRouter.maybeOf(context); // null when the page is shown alone (golden / screenshot tests)
    final pending = ref.read(tokenStoreProvider).access(); // one read, shared by the quick check and the late check below
    final paired = await withDeadline<bool?>(
      () async => (await pending) != null,
      StartupLimits.storageTimeout,
      null,
    ).timeout(StartupLimits.splashMax, onTimeout: () => null);
    if (!mounted) return;
    final target = decideTarget(paired: paired);
    // Debug builds only (the CI emulator gate reads this line from logcat; release builds print nothing).
    if (kDebugMode) debugPrint('SINDHU_GATE splash_end_ms=${sw.elapsedMilliseconds} target=${target.name} paired=$paired');
    router?.go(target == StartTarget.home ? '/home' : '/pair');
    if (paired == null && router != null) {
      // The storage was slow, not empty (found in the CI emulator gate: a restart landed on the pairing screen although the phone was paired).
      // Keep waiting quietly: when it finally answers with a token and the owner is still on the pairing screen, open Home.
      lateTokenAnswer(pending).then((late) {
        if (late && router.routerDelegate.currentConfiguration.uri.path == '/pair') {
          if (kDebugMode) debugPrint('SINDHU_GATE late_token -> /home');
          router.go('/home');
        }
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(Tok.s24),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              Image.asset('assets/brand/splash.png', width: 150, height: 150, semanticLabel: 'SINDHU'),
              Text(l.appName, style: Theme.of(context).textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.w700)),
              Text(l.tagline, textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context))),
              const SizedBox(height: 36),
              SizedBox(width: 220, child: LinearProgressIndicator(borderRadius: BorderRadius.circular(4))),
            ]),
          ),
        ),
      ),
    );
  }
}
