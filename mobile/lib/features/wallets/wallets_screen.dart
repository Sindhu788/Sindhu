import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/theme.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/charts.dart';
import '../../widgets/common.dart';
import '../journal/journal_screen.dart';

class WalletsScreen extends ConsumerWidget {
  const WalletsScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final epoch = ref.watch(homeProvider).valueOrNull?.data.epoch;
    return Scaffold(
      appBar: AppBar(title: Text(l.walletsTitle)),
      body: AsyncBody<WalletsData>(
        value: ref.watch(walletsProvider),
        onRefresh: () => ref.refresh(walletsProvider.future),
        isEmpty: (w) => w.main.isEmpty && w.lab.isEmpty,
        builder: (context, w) => [
          if (w.main.isNotEmpty) _Header(l.walletMain),
          for (final c in w.main) _WalletTile(card: c, epoch: epoch),
          if (w.lab.isNotEmpty) _Header(l.walletLab),
          for (final c in w.lab) _WalletTile(card: c),
          if (w.note.isNotEmpty) Padding(padding: const EdgeInsets.only(top: Tok.s12), child: Text(w.note, style: TextStyle(color: Tok.mutedOf(context), fontSize: 12))),
          const SourceText('/api/mobile/v1/wallets (same as web Wallets page)'),
        ],
      ),
    );
  }
}

class _Header extends StatelessWidget {
  const _Header(this.text);
  final String text;
  @override
  Widget build(BuildContext context) =>
      Padding(padding: const EdgeInsets.fromLTRB(4, Tok.s8, 4, Tok.s8), child: Text(text, style: Theme.of(context).textTheme.titleSmall));
}

class _WalletTile extends StatelessWidget {
  const _WalletTile({required this.card, this.epoch});
  final WalletCard card;
  final int? epoch;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Padding(
      padding: const EdgeInsets.only(bottom: Tok.s12),
      child: Card(
        child: InkWell(
          borderRadius: BorderRadius.circular(Tok.radius),
          onTap: () {
            tapHaptic();
            context.push('/wallets/${Uri.encodeComponent(card.id)}');
          },
          child: Padding(
            padding: const EdgeInsets.all(Tok.s16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Expanded(child: Text(card.name, style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w700))),
                VerdictChip(card.status),
                const Icon(Icons.chevron_right),
              ]),
              Text(card.label, style: TextStyle(color: Tok.mutedOf(context), fontSize: 12)),
              gap(),
              TileGrid(minTile: 100, children: [
                StatTile(label: l.walletCash, value: money(card.cash)),
                StatTile(label: l.walletEquity, value: money(card.equity)),
                StatTile(label: l.walletPnl, value: money(card.pnl), color: Tok.signOf(context, card.pnl)),
              ]),
              gap(Tok.s8),
              Text([l.walletOpenClosed(card.open, card.closed), if (epoch != null && card.type == 'MAIN') l.walletEpoch(epoch!)].join(' · '),
                  style: TextStyle(color: Tok.mutedOf(context))),
              if (card.stateReason.isNotEmpty)
                Padding(padding: const EdgeInsets.only(top: 6), child: Text(card.stateReason, maxLines: 3, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 12))),
            ]),
          ),
        ),
      ),
    );
  }
}

class WalletDetailScreen extends ConsumerWidget {
  const WalletDetailScreen({super.key, required this.id});
  final String id;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(id)),
      body: AsyncBody<WalletDetail>(
        value: ref.watch(walletProvider(id)),
        onRefresh: () => ref.refresh(walletProvider(id).future),
        builder: (context, w) => [
          SectionCard(
            title: l.walletEquityCurve,
            child: TimeChart(
              name: l.walletEquityCurve,
              series: [ChartSeries(l.walletEquity, w.curve, Theme.of(context).colorScheme.primary, fill: true)],
              yFormat: (v) => money(v, digits: 0),
            ),
          ),
          gap(),
          SectionCard(
            title: l.walletStats,
            child: TileGrid(children: [
              StatTile(label: l.walletCash, value: money(w.card.cash)),
              StatTile(label: l.walletEquity, value: money(w.card.equity)),
              StatTile(label: l.walletNetPnl, value: money(w.netPnl), color: Tok.signOf(context, w.netPnl)),
              StatTile(label: l.walletWinPct, value: pct(w.winPct)),
              StatTile(label: l.walletPf, value: num2(w.pf)),
              StatTile(label: l.walletMaxDd, value: pct(w.maxDdPct), color: (w.maxDdPct ?? 0) < 0 ? Tok.badOf(context) : null),
            ]),
          ),
          gap(),
          SectionCard(
            title: '${l.walletOpenPositions} (${w.open.length})',
            child: Column(children: [
              if (w.open.isEmpty) Text(l.empty, style: TextStyle(color: Tok.mutedOf(context))),
              for (final p in w.open) PositionTile(p),
            ]),
          ),
          gap(),
          SectionCard(
            title: '${l.walletHistory} (${w.closedTrades})',
            child: Column(children: [
              if (w.trades.isEmpty) Text(l.empty, style: TextStyle(color: Tok.mutedOf(context))),
              for (final p in w.trades.take(50)) PositionTile(p),
            ]),
          ),
          if (w.whyNot.isNotEmpty) ...[
            gap(),
            SectionCard(
              title: l.walletWhyNot,
              child: Column(children: [for (final e in w.whyNot.entries) KV(e.key.replaceAll('_', ' '), '${e.value}')]),
            ),
          ],
          SourceText('/api/mobile/v1/wallets/$id'),
        ],
      ),
    );
  }
}

class PositionTile extends StatelessWidget {
  const PositionTile(this.p, {super.key});
  final Position p;
  @override
  Widget build(BuildContext context) => ListTile(
        contentPadding: EdgeInsets.zero,
        title: Text('${p.symbol} · ${p.side.toUpperCase()}', style: const TextStyle(fontWeight: FontWeight.w600)),
        subtitle: Text('${p.strategy}\n${utcPkt(p.closedAt.isNotEmpty ? p.closedAt : p.openedAt)}', maxLines: 2, overflow: TextOverflow.ellipsis),
        trailing: Text(p.pnl == null ? price(p.entry) : money(p.pnl), style: TextStyle(color: Tok.signOf(context, p.pnl), fontWeight: FontWeight.w700)),
        onTap: () => showDetailSheet(context, title: '${p.symbol} · ${p.side.toUpperCase()}', rows: positionRows(context, p)),
      );
}

List<(String, String)> positionRows(BuildContext context, Position p) {
  final l = L.of(context);
  return [
    (l.posStatus, p.status),
    (l.posSide, p.side),
    ('Strategy', p.strategy),
    (l.posEntry, price(p.entry)),
    (l.posStop, price(p.stop)),
    (l.posTarget, price(p.target)),
    (l.posExit, price(p.exit)),
    (l.walletPnl, money(p.pnl)),
    (l.posTime, utcPkt(p.openedAt)),
    if (p.closedAt.isNotEmpty) ('${l.posExit} ${l.posTime}', utcPkt(p.closedAt)),
    if (p.reason.isNotEmpty) (l.posReason, p.reason),
  ];
}
