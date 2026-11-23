import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/config.dart';
import '../../core/errors.dart';
import '../../core/theme.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';

/// Splash + cold start: wakes the free server (up to ~90 s, calm progress, never a raw error), checks the app version,
/// then goes to pairing or Home.
class SplashScreen extends ConsumerStatefulWidget {
  const SplashScreen({super.key});
  @override
  ConsumerState<SplashScreen> createState() => _SplashState();
}

class _SplashState extends ConsumerState<SplashScreen> {
  int _waited = 0;
  AppError? _error;
  bool _tooOld = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _start());
  }

  Future<void> _start() async {
    setState(() {
      _error = null;
      _waited = 0;
    });
    try {
      final meta = Meta.fromJson(await ref.read(apiProvider).wake(onTick: (s) => mounted ? setState(() => _waited = s) : null));
      if (!mounted) return; // the owner may have left the splash while the server was waking
      if (versionLess(AppConfig.appVersion, meta.minVersion)) {
        setState(() => _tooOld = true);
        return;
      }
      final paired = await ref.read(tokenStoreProvider).access() != null;
      if (mounted) context.go(paired ? '/home' : '/pair');
    } on AppError catch (e) {
      if (!mounted) return;
      final paired = await ref.read(tokenStoreProvider).access() != null;
      if (!mounted) return;
      // Offline but already paired: open the app on cached data instead of blocking the owner.
      if (paired && e.kind == ErrorKind.network && mounted) {
        context.go('/home');
        return;
      }
      setState(() => _error = e);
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
              if (_tooOld)
                Text('Update needed / App update karo', textAlign: TextAlign.center, style: TextStyle(color: Tok.warnOf(context)))
              else if (_error == null) ...[
                SizedBox(
                  width: 220,
                  child: LinearProgressIndicator(
                    value: _waited == 0 ? null : (_waited / AppConfig.coldStartMaxSeconds).clamp(0.05, 1.0),
                    borderRadius: BorderRadius.circular(4),
                  ),
                ),
                const SizedBox(height: Tok.s16),
                Text(l.waking, style: const TextStyle(fontWeight: FontWeight.w600)),
                if (_waited > 0) ...[
                  const SizedBox(height: 6),
                  Text(l.wakingHelp, textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context))),
                  Text(l.wakingProgress(_waited, AppConfig.coldStartMaxSeconds), style: TextStyle(color: Tok.mutedOf(context), fontSize: 12)),
                ],
              ] else ...[
                Icon(Icons.cloud_off, color: Tok.mutedOf(context), size: 40),
                const SizedBox(height: Tok.s12),
                Text(_error!.message(l), textAlign: TextAlign.center),
                const SizedBox(height: Tok.s16),
                FilledButton.icon(onPressed: _start, icon: const Icon(Icons.refresh), label: Text(l.retry)),
              ],
            ]),
          ),
        ),
      ),
    );
  }
}
