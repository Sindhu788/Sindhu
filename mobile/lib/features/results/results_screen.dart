import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/theme.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/charts.dart';
import '../../widgets/common.dart';

String groupName(L l, String status) => switch (status) {
      'active' => l.groupActive,
      'shadow' => l.groupShadow,
      'inactive' => l.groupInactive,
      'paused' => l.groupPaused,
      _ => status,
    };

class ResultsScreen extends ConsumerWidget {
  const ResultsScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.resultsTitle), actions: [
        IconButton(tooltip: l.gResearchHub, onPressed: () => context.push('/research'), icon: const Icon(Icons.science_outlined)),
        TextButton(onPressed: () => context.push('/results/names'), child: Text(l.resultsNames)),
      ]),
      body: AsyncBody<ResultsData>(
        value: ref.watch(resultsProvider),
        onRefresh: () => ref.refresh(resultsProvider.future),
        builder: (context, r) => [
          Card(
            child: ListTile(
              leading: const Icon(Icons.science_outlined),
              title: Text(l.gResearchHub),
              subtitle: Text(l.gResearchHubSub),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => context.push('/research'),
            ),
          ),
          gap(),
          SectionCard(
            title: l.resultsWhyCash,
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              for (final w in r.whyCash) Padding(padding: const EdgeInsets.only(bottom: 6), child: Text('• $w')),
              const SourceText('Results page (web) · docs/backtests/LOCKBOX_REGISTER.json'),
            ]),
          ),
          gap(),
          SectionCard(title: l.resultsVerdicts, child: Column(children: [CountBars(counts: r.verdictCounts), SourceText(r.sources.join(', '))])),
          gap(),
          Text(l.resultsGroups, style: Theme.of(context).textTheme.titleMedium),
          gap(Tok.s8),
          for (final g in r.groups) _GroupCard(g),
          gap(),
          SectionCard(
            title: '${l.resultsBest} / ${l.resultsWorst}',
            child: Column(children: [
              for (final s in r.top.take(3)) KV('${s.short} · ${s.name}', 'PF ${num2(s.pf)} · ${s.trades}', color: Tok.goodOf(context)),
              const Divider(),
              for (final s in r.bottom.take(3)) KV('${s.short} · ${s.name}', 'PF ${num2(s.pf)} · ${s.trades}', color: Tok.badOf(context)),
              const SourceText('backtest results (profit factor, trades), Results page'),
            ]),
          ),
        ],
      ),
    );
  }
}

class _GroupCard extends StatelessWidget {
  const _GroupCard(this.g);
  final StrategyGroup g;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final counts = g.verdictCounts;
    final line = counts.entries.map((e) => '${e.key} ${e.value}').join(' · ');
    return Padding(
      padding: const EdgeInsets.only(bottom: Tok.s12),
      child: Card(
        child: InkWell(
          borderRadius: BorderRadius.circular(Tok.radius),
          onTap: () => context.push('/results/group/${g.status}'),
          child: Padding(
            padding: const EdgeInsets.all(Tok.s16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Expanded(child: Text(groupName(l, g.status), style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700))),
                Text(l.resultsCount(g.strategies.length), style: TextStyle(color: Tok.mutedOf(context))),
                const Icon(Icons.chevron_right),
              ]),
              gap(Tok.s8),
              Text(line),
              Wrap(spacing: 6, runSpacing: 6, children: [for (final s in g.strategies.take(8)) Chip(label: Text(s.name), visualDensity: VisualDensity.compact)]),
            ]),
          ),
        ),
      ),
    );
  }
}

class GroupDetailScreen extends ConsumerWidget {
  const GroupDetailScreen({super.key, required this.status});
  final String status;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(groupName(l, status))),
      body: AsyncBody<ResultsData>(
        value: ref.watch(resultsProvider),
        onRefresh: () => ref.refresh(resultsProvider.future),
        builder: (context, r) {
          final g = r.groups.firstWhere((x) => x.status == status, orElse: () => StrategyGroup(status, const []));
          return [
            SectionCard(child: CountBars(counts: g.verdictCounts, height: 130)),
            gap(),
            for (final s in g.strategies)
              Card(
                margin: const EdgeInsets.only(bottom: Tok.s8),
                child: ListTile(
                  title: Text('${s.name} · ${s.title}', maxLines: 2, overflow: TextOverflow.ellipsis),
                  subtitle: Text('${s.code} · ${l.resultsLockbox}: ${s.lockboxAttempts} · ${l.resultsEligible}: ${s.eligible ? 'yes' : 'no'}'),
                  trailing: VerdictChip(s.verdict),
                ),
              ),
            const SourceText('/api/mobile/v1/results (Results page, lockbox register)'),
          ];
        },
      ),
    );
  }
}

class NamesScreen extends ConsumerWidget {
  const NamesScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.resultsNames)),
      body: AsyncBody<ResultsData>(
        value: ref.watch(resultsProvider),
        onRefresh: () => ref.refresh(resultsProvider.future),
        builder: (context, r) {
          final keys = r.nameToCode.keys.toList()..sort((a, b) => (int.tryParse(a.substring(2)) ?? 0).compareTo(int.tryParse(b.substring(2)) ?? 0));
          return [
            SectionCard(child: Column(children: [for (final k in keys) KV(k, r.nameToCode[k]!)])),
            const SourceText('name_to_code, /api/mobile/v1/results'),
          ];
        },
      ),
    );
  }
}
