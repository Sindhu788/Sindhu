import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/theme.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/brain.dart';
import '../../widgets/common.dart';

/// Home: the animated brain panel, system state, market gate, why there are no trades (plain words), today's cards, the
/// latest events and the open-alert count. Pull to refresh.
class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final health = ref.watch(healthProvider);
    final openAlerts = health.valueOrNull?.data.openAlerts ?? 0;
    return Scaffold(
      appBar: AppBar(title: Text(l.appName), actions: [
        IconButton(
          tooltip: l.alertsTitle,
          onPressed: () => context.push('/more/alerts'),
          icon: Badge(isLabelVisible: openAlerts > 0, label: Text('$openAlerts'), child: const Icon(Icons.notifications_outlined)),
        ),
      ]),
      body: AsyncBody<HomeData>(
        value: ref.watch(homeProvider),
        onRefresh: () async {
          ref.invalidate(healthProvider);
          await ref.refresh(homeProvider.future).then((_) {});
        },
        builder: (context, h) => [
          if (h.demo) Text(l.demo, style: TextStyle(color: Tok.warnOf(context), fontWeight: FontWeight.w700)),
          SectionCard(
            child: Column(children: [
              BrainPanel(mood: h.lightColor, semantics: '${l.homeTitle}: ${h.sentence}'),
              Text(h.sentence, textAlign: TextAlign.center, style: Theme.of(context).textTheme.titleMedium),
              gap(Tok.s8),
              Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                Icon(Icons.circle, size: 10, color: h.engineRunning == true ? Tok.goodOf(context) : Tok.badOf(context)),
                const SizedBox(width: 6),
                Flexible(child: Text(h.engineRunning == true ? l.engineRunning : l.engineStopped, style: TextStyle(color: Tok.mutedOf(context)))),
              ]),
            ]),
          ),
          gap(),
          SectionCard(
            title: l.homeState,
            child: Column(children: [
              KV(l.homeState, h.state.replaceAll('_', ' ')),
              KV(l.homeRegime, h.regime.isEmpty ? '--' : h.regime),
              KV(l.homeIdle, h.idleReason.isEmpty ? '--' : h.idleReason),
              KV(l.homeLastScan, h.lastScan),
            ]),
          ),
          gap(),
          TileGrid(children: [
            StatTile(label: l.homeEquity, value: money(h.equity), icon: Icons.account_balance_wallet_outlined),
            StatTile(label: l.homeOpen, value: '${h.openPositions}', icon: Icons.swap_vert),
            StatTile(label: l.homeDayPnl, value: money(h.dayPnl), color: Tok.signOf(context, h.dayPnl), icon: Icons.today),
            StatTile(label: l.homeAlerts, value: '$openAlerts', color: openAlerts > 0 ? Tok.warnOf(context) : null, icon: Icons.notifications_none),
          ]),
          gap(),
          SectionCard(title: l.homeStrategies, child: Text(l.homeStrategiesValue(h.active, h.shadow, h.paused))),
          gap(),
          SectionCard(
            title: l.homeFeed,
            child: Column(children: [
              if (h.feed.isEmpty) Text(l.empty),
              for (final f in h.feed)
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  dense: true,
                  leading: Icon(_eventIcon(f.event), color: Tok.mutedOf(context)),
                  title: Text(f.text, maxLines: 2, overflow: TextOverflow.ellipsis),
                  subtitle: Text(f.at, style: const TextStyle(fontSize: 11)),
                ),
            ]),
          ),
          const SourceText('/api/mobile/v1/home (brain panel)'),
          gap(),
          Text(l.paperOnly, textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context), fontSize: 12)),
        ],
      ),
    );
  }
}

IconData _eventIcon(String e) => switch (e) {
      'open' => Icons.login,
      'close' => Icons.logout,
      'rejected' => Icons.block,
      'shadow' => Icons.visibility_outlined,
      _ => Icons.bolt_outlined,
    };
