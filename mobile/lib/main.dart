import 'dart:ui';

import 'package:flutter/foundation.dart' show debugPrint, kDebugMode;
import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:path_provider/path_provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'app/providers.dart';
import 'app/router.dart';
import 'core/cache.dart';
import 'core/crash.dart';
import 'core/startup.dart';
import 'data/grand.dart';
import 'core/theme.dart';
import 'features/lock/lock_screen.dart';
import 'l10n/app_localizations.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  // P5-CI: nothing before the first frame may wait forever. A cache that does not open in 3 s is replaced by a memory cache
  // for this run (the app still starts; offline data is simply empty until the next start).
  final ApiCache cache = await withDeadline<ApiCache>(
      () async => HiveApiCache.open((await getApplicationSupportDirectory()).path), const Duration(seconds: 3), MemoryApiCache());
  final prefs = await SharedPreferences.getInstance();
  runApp(ProviderScope(
    overrides: [cacheProvider.overrideWithValue(cache), prefsProvider.overrideWithValue(prefs)],
    child: const SindhuApp(),
  ));
}

class SindhuApp extends ConsumerStatefulWidget {
  const SindhuApp({super.key});
  @override
  ConsumerState<SindhuApp> createState() => _SindhuAppState();
}

class _SindhuAppState extends ConsumerState<SindhuApp> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => ref.read(prefsStateProvider.notifier).applySecure());
    _crashHooks();
  }

  /// GGM M3: sanitised crash reports to our own server (no third party). Off when the remote flag m3_crash_reports is off.
  void _crashHooks() {
    final reporter = CrashReporter(ref.read(apiProvider));
    bool on() => ref.read(flagsProvider)['m3_crash_reports'] ?? localFlags['m3_crash_reports'] ?? false;
    final previous = FlutterError.onError;
    FlutterError.onError = (details) {
      previous?.call(details);
      if (on()) reporter.report(details.exception, details.stack, kind: 'FlutterError');
    };
    PlatformDispatcher.instance.onError = (error, stack) {
      if (on()) reporter.report(error, stack);
      return true;
    };
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final router = ref.read(routerProvider);
      router.routerDelegate.addListener(() {
        reporter.screen = router.routerDelegate.currentConfiguration.uri.path;
        if (kDebugMode) debugPrint('SINDHU_GATE route=${reporter.screen}'); // debug builds only: read by the CI emulator gate
      });
    });
  }

  @override
  Widget build(BuildContext context) {
    final p = ref.watch(prefsStateProvider);
    return MaterialApp.router(
      title: 'SINDHU',
      debugShowCheckedModeBanner: false,
      theme: buildTheme(Brightness.light),
      darkTheme: buildTheme(Brightness.dark),
      themeMode: p.theme,
      locale: p.locale,
      supportedLocales: L.supportedLocales,
      localizationsDelegates: const [L.delegate, GlobalMaterialLocalizations.delegate, GlobalWidgetsLocalizations.delegate, GlobalCupertinoLocalizations.delegate],
      // Large system fonts are respected up to 1.3x (beyond that layouts would overflow on 360 dp phones).
      builder: (context, child) {
        final mq = MediaQuery.of(context);
        // App lock (Part C) covers the whole router: locked = nothing underneath is visible, touchable or read by TalkBack.
        return MediaQuery(data: mq.copyWith(textScaler: mq.textScaler.clamp(maxScaleFactor: 1.3)), child: LockGate(child: child!));
      },
      routerConfig: ref.watch(routerProvider),
    );
  }
}
