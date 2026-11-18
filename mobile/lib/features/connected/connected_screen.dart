import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/api.dart';
import '../../core/providers.dart';
import '../../core/theme.dart';

/// Smoke screen: "Connected" with /me and /system/health. Full screens come in Prompt 2.
final _smokeProvider = FutureProvider.autoDispose<(Map<String, dynamic>, Map<String, dynamic>)>((ref) async {
  final api = ref.watch(apiProvider);
  final me = await api.get('/me');
  final health = await api.get('/system/health');
  return (me, health);
});

class ConnectedScreen extends ConsumerWidget {
  const ConnectedScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final s = ref.watch(stringsProvider);
    final data = ref.watch(_smokeProvider);
    return Scaffold(
      appBar: AppBar(title: Text(s.t('appName')), actions: [
        TextButton(onPressed: () => ref.read(langProvider.notifier).toggle(), child: Text(s.t('language'))),
        IconButton(tooltip: s.t('refresh'), onPressed: () => ref.invalidate(_smokeProvider), icon: const Icon(Icons.refresh)),
      ]),
      body: SafeArea(
        child: data.when(
          loading: () => Center(child: Text(s.t('waking'))),
          error: (e, _) {
            final unauthorized = e is ApiError && e.status == 401;
            if (unauthorized) {
              WidgetsBinding.instance.addPostFrameCallback((_) async {
                await ref.read(tokenStoreProvider).clear();
                if (context.mounted) context.go('/pair');
              });
            }
            return Center(
              child: Column(mainAxisSize: MainAxisSize.min, children: [
                Text(s.t('offline'), textAlign: TextAlign.center),
                FilledButton(onPressed: () => ref.invalidate(_smokeProvider), child: Text(s.t('retry'))),
              ]),
            );
          },
          data: (d) {
            final me = d.$1;
            final h = d.$2;
            final dev = (me['device'] as Map<String, dynamic>?) ?? {};
            final alerts = (h['open_alerts'] as List<dynamic>?) ?? [];
            String v(Object? x) => (x == null || x.toString().isEmpty) ? s.t('none') : x.toString();
            final backup = h['last_backup'] as Map<String, dynamic>?;
            return ListView(padding: const EdgeInsets.all(16), children: [
              Row(children: [
                const Icon(Icons.check_circle, color: Tok.good, size: 32),
                const SizedBox(width: 8),
                Text('${s.t('connected')} ✅', style: Theme.of(context).textTheme.headlineSmall),
              ]),
              if (me['demo'] == true) Text(s.t('demo'), style: const TextStyle(color: Tok.warn)),
              const SizedBox(height: 12),
              _card(context, [
                _row(s.t('device'), v(dev['name'])),
                _row(s.t('scopes'), v((dev['scopes'] as List<dynamic>?)?.join(', '))),
                _row(s.t('commit'), v(me['server_commit'])),
              ]),
              const SizedBox(height: 12),
              Text(s.t('health'), style: Theme.of(context).textTheme.titleMedium),
              _card(context, [
                _row(s.t('lastHeartbeat'), v(h['last_heartbeat_text'])),
                _row(s.t('lastTracker'), v(h['last_tracker_record'])),
                _row(s.t('lastCandle'), v(h['last_fresh_candle'])),
                _row(s.t('lastBackup'), v(backup?['text'])),
                _row(s.t('openAlerts'), alerts.isEmpty ? s.t('none') : alerts.length.toString()),
              ]),
              const SizedBox(height: 16),
              Text(s.t('paperOnly'), textAlign: TextAlign.center),
              const SizedBox(height: 16),
              OutlinedButton(
                onPressed: () async {
                  await ref.read(tokenStoreProvider).clear();
                  if (context.mounted) context.go('/pair');
                },
                child: Text(s.t('unpair')),
              ),
            ]);
          },
        ),
      ),
    );
  }

  Widget _card(BuildContext c, List<Widget> rows) => Card(child: Padding(padding: const EdgeInsets.all(12), child: Column(children: rows)));
  Widget _row(String k, String v) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 6),
        child: Row(children: [Expanded(child: Text(k)), Flexible(child: Text(v, textAlign: TextAlign.end))]),
      );
}
