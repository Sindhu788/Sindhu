import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/theme.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/charts.dart';
import '../../widgets/common.dart';

/// Portfolio Lab: S-A-vt shadow tracker vs BTC buy-and-hold, drawdown, in-market %, days recorded, backfilled days,
/// countdown to the decision date and an honest caveat. Record only: nothing here can trade.
class LabScreen extends ConsumerWidget {
  const LabScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.labTitle)),
      body: AsyncBody<LabData>(
        value: ref.watch(labProvider),
        onRefresh: () => ref.refresh(labProvider.future),
        builder: (context, d) {
          final savt = d.accounts['SAVT:1000'], btc = d.accounts['BTCBH:1000'], sa = d.accounts['SA:1000'];
          final primary = Theme.of(context).colorScheme.primary;
          final inMkt = (savt?.inMarket.isNotEmpty ?? false) ? savt!.inMarket.last : null;
          return [
            Card(
              child: ListTile(
                leading: const Icon(Icons.science),
                title: Text(l.labwEntry, style: const TextStyle(fontWeight: FontWeight.w600)),
                subtitle: Text(l.labwEntrySub),
                trailing: const Icon(Icons.chevron_right),
                onTap: () {
                  tapHaptic();
                  context.go('/lab/wallets');
                },
              ),
            ),
            Card(
              child: ListTile(
                leading: const Icon(Icons.add_box_outlined),
                title: Text(l.zCustomLab, style: const TextStyle(fontWeight: FontWeight.w600)),
                subtitle: Text(l.zCustomLabSub),
                trailing: const Icon(Icons.chevron_right),
                onTap: () {
                  tapHaptic();
                  context.go('/lab/custom');
                },
              ),
            ),
            gap(),
            Text(l.labSub, style: TextStyle(color: Tok.mutedOf(context))),
            gap(),
            TileGrid(children: [
              StatTile(label: l.labDays, value: '${d.daysRecorded}', icon: Icons.calendar_month),
              StatTile(label: l.labInMarket, value: pct(inMkt, digits: 0), icon: Icons.pie_chart_outline),
              StatTile(label: l.labDecision, value: d.decisionDate, icon: Icons.flag_outlined),
              StatTile(label: l.labCountdown(d.daysLeft(DateTime.now().toUtc())), value: '${d.daysLeft(DateTime.now().toUtc())}', icon: Icons.hourglass_bottom),
            ]),
            gap(),
            SectionCard(
              title: l.labEquity,
              child: TimeChart(
                name: l.labEquity,
                series: [
                  if (savt != null) ChartSeries('S-A-vt', savt.points(savt.equity), primary, fill: true),
                  if (btc != null) ChartSeries('BTC buy-and-hold', btc.points(btc.equity), Tok.warnOf(context)),
                  if (sa != null) ChartSeries('S-A', sa.points(sa.equity), Tok.mutedOf(context)),
                ],
                yFormat: (v) => money(v, digits: 0),
              ),
            ),
            gap(),
            SectionCard(
              title: l.labDrawdown,
              child: TimeChart(
                name: l.labDrawdown,
                height: 150,
                showRange: false,
                series: [
                  if (savt != null) ChartSeries('S-A-vt', savt.points(savt.drawdown), primary),
                  if (btc != null) ChartSeries('BTC buy-and-hold', btc.points(btc.drawdown), Tok.badOf(context)),
                ],
                yFormat: (v) => '${v.toStringAsFixed(1)}%',
              ),
            ),
            gap(),
            SectionCard(
              title: l.labAccount,
              child: Column(children: [
                for (final e in d.accounts.entries)
                  KV(e.key.replaceAll('SAVT', 'S-A-vt').replaceAll('BTCBH', 'BTC B&H').replaceAll('SA:', 'S-A:'),
                      e.value.equity.isEmpty ? '--' : '${money(e.value.equity.last)} · ${pct(e.value.inMarket.last, digits: 0)} in market'),
                KV(l.labBackfilled, d.backfilled.isEmpty ? l.labNone : d.backfilled.join(', ')),
              ]),
            ),
            gap(),
            Card(
              color: Tok.warnOf(context).withValues(alpha: 0.10),
              child: Padding(
                padding: const EdgeInsets.all(Tok.s16),
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Row(children: [Icon(Icons.info_outline, color: Tok.warnOf(context)), const SizedBox(width: 8), Text(l.labCaveatTitle, style: const TextStyle(fontWeight: FontWeight.w700))]),
                  gap(Tok.s8),
                  Text(l.labCaveat),
                ]),
              ),
            ),
            if (d.criteria.isNotEmpty) ...[
              gap(),
              SectionCard(
                title: l.labRobust,
                trailing: VerdictChip(d.verdict),
                child: Column(children: [
                  for (final c in d.criteria)
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      leading: Icon(c.pass ? Icons.check_circle : Icons.cancel, color: c.pass ? Tok.goodOf(context) : Tok.badOf(context)),
                      title: Text(c.name),
                      subtitle: Text(c.detail),
                    ),
                ]),
              ),
            ],
            const SourceText('/api/mobile/v1/portfolio-lab (p13_shadow tracker, docs/P13_RESULTS.md)'),
          ];
        },
      ),
    );
  }
}
