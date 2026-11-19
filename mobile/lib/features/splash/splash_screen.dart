import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/api.dart';
import '../../core/config.dart';
import '../../core/providers.dart';

/// Splash: wakes the server (Render cold start, up to ~90 s), then goes to pairing or to the connected screen.
class SplashScreen extends ConsumerStatefulWidget {
  const SplashScreen({super.key});
  @override
  ConsumerState<SplashScreen> createState() => _SplashState();
}

class _SplashState extends ConsumerState<SplashScreen> {
  int _waited = 0;
  String? _error;

  @override
  void initState() {
    super.initState();
    _start();
  }

  Future<void> _start() async {
    setState(() => _error = null);
    final api = ref.read(apiProvider);
    try {
      await api.wake(onTick: (s) => mounted ? setState(() => _waited = s) : null);
      final hasToken = await ref.read(tokenStoreProvider).access() != null;
      if (mounted) context.go(hasToken ? '/connected' : '/pair');
    } on ApiError {
      if (mounted) setState(() => _error = 'offline');
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = ref.watch(stringsProvider);
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              Image.asset('assets/brand/splash.png', width: 160, height: 160),
              const SizedBox(height: 8),
              Text(s.t('appName'), style: Theme.of(context).textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.w700)),
              Text(s.t('tagline'), textAlign: TextAlign.center),
              const SizedBox(height: 32),
              if (_error == null) ...[
                const CircularProgressIndicator(),
                const SizedBox(height: 16),
                Text(s.t('waking')),
                if (_waited > 0) Text('${s.t('wakingHelp')} ($_waited / ${AppConfig.coldStartMaxSeconds}s)', textAlign: TextAlign.center),
              ] else ...[
                Text(s.t(_error!), textAlign: TextAlign.center),
                const SizedBox(height: 12),
                FilledButton(onPressed: _start, child: Text(s.t('retry'))),
              ],
            ]),
          ),
        ),
      ),
    );
  }
}
