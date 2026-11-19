import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:path_provider/path_provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'app/providers.dart';
import 'app/router.dart';
import 'core/cache.dart';
import 'core/theme.dart';
import 'features/lock/lock_screen.dart';
import 'l10n/app_localizations.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final cache = await HiveApiCache.open((await getApplicationSupportDirectory()).path);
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
