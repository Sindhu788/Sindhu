import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/errors.dart';
import '../../core/theme.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/charts.dart';
import '../../widgets/common.dart';
import '../usability/usability.dart';
import '../lock/lock_screen.dart';

/// Mobile P3 Part F: the five LAB research wallets (strategies grouped by their stored backtest results). Paper only, research only.
class LabDisclaimer extends StatelessWidget {
  const LabDisclaimer(this.text, {super.key});
  final String text;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Card(
      color: Tok.warnOf(context).withValues(alpha: 0.10),
      child: Padding(
        padding: const EdgeInsets.all(Tok.s12),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Icon(Icons.info_outline, color: Tok.warnOf(context)),
          const SizedBox(width: Tok.s8),
          Expanded(child: Text(text.isEmpty ? l.labwDisclaimer : text, semanticsLabel: l.labwDisclaimer)),
        ]),
      ),
    );
  }
}

class LabStatusChip extends StatelessWidget {
  const LabStatusChip(this.status, {super.key});
  final String status;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final (text, c) = switch (status) {
      'active' => (l.labwActive, Tok.goodOf(context)),
      'paused' => (l.labwPaused, Tok.warnOf(context)),
      _ => (l.labwEmpty, Tok.mutedOf(context)),
    };
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(color: c.withValues(alpha: 0.15), borderRadius: BorderRadius.circular(20)),
      child: Text(text, style: TextStyle(color: c, fontSize: 12, fontWeight: FontWeight.w700)),
    );
  }
}

class LabWalletsScreen extends ConsumerWidget {
  const LabWalletsScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.labwTitle)),
      body: AsyncBody<LabOverview>(
        value: ref.watch(labWalletsProvider),
        onRefresh: () => ref.refresh(labWalletsProvider.future),
        builder: (context, d) => [
          LabDisclaimer(d.disclaimer),
          gap(),
          for (final w in d.wallets) ...[
            Card(
              clipBehavior: Clip.antiAlias,
              child: InkWell(
                onTap: () {
                  tapHaptic();
                  context.go('/lab/wallets/${w.id}');
                },
                child: Padding(
                  padding: const EdgeInsets.all(Tok.s16),
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Row(children: [
                      Expanded(
                        child: Text('${w.id} · ${w.name}',
                            style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w600)),
                      ),
                      LabStatusChip(w.status),
                    ]),
                    const SizedBox(height: 4),
                    Text(w.rule, style: TextStyle(color: Tok.mutedOf(context), fontSize: 13)),
                    const SizedBox(height: Tok.s8),
                    if (w.empty)
                      Text(l.labwNoEligible, style: TextStyle(color: Tok.mutedOf(context), fontStyle: FontStyle.italic))
                    else
                      Wrap(spacing: Tok.s16, runSpacing: 4, children: [
                        Text(l.labwMembers(w.members)),
                        Text('${l.labwEquity}: ${money(w.equity)}'),
                        Text('${l.labwPnl}: ${money(w.pnl)} (${pct(w.pnlPct, digits: 2)})', style: TextStyle(color: Tok.signOf(context, w.pnl))),
                      ]),
                  ]),
                ),
              ),
            ),
            gap(Tok.s8),
          ],
          if (d.overlap.isNotEmpty) KV(l.labwOverlap, '${d.overlap.length}'),
          KV(l.labwIneligible, '${d.ineligible}'),
          KV(l.labwSnapshot, d.snapshotId.isEmpty ? '--' : d.snapshotId),
          const SourceText('/api/mobile/v1/lab/wallets (backtest_runs lockbox, docs/LAB_WALLETS.md)'),
        ],
      ),
    );
  }
}

class LabWalletDetailScreen extends ConsumerWidget {
  const LabWalletDetailScreen({super.key, required this.id});
  final String id;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(id)),
      body: AsyncBody<LabWalletDetail>(
        value: ref.watch(labWalletProvider(id)),
        onRefresh: () {
          ref.invalidate(labEquityProvider(id));
          return ref.refresh(labWalletProvider(id).future);
        },
        builder: (context, d) {
          final c = d.card;
          return [
            Row(children: [
              Expanded(child: Text(c.name, style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w700))),
              LabStatusChip(c.status),
            ]),
            Text(c.rule, style: TextStyle(color: Tok.mutedOf(context))),
            gap(),
            LabDisclaimer(d.disclaimer),
            gap(),
            TileGrid(children: [
              StatTile(label: l.labwEquity, value: money(c.equity), icon: Icons.account_balance_wallet_outlined),
              StatTile(label: l.labwPnl, value: money(c.pnl), icon: Icons.trending_up, color: Tok.signOf(context, c.pnl)),
              StatTile(label: l.labwMembersTitle, value: '${c.members}', icon: Icons.groups_outlined),
              StatTile(label: l.labwOpen, value: '${c.open}', icon: Icons.layers_outlined),
            ]),
            gap(),
            if (!c.empty) ...[
              _LabEquityCard(id: id),
              gap(),
              _PauseButton(card: c),
              gap(),
            ],
            if (!c.empty) ...[
              OutlinedButton.icon(
                onPressed: () => context.go('/lab/wallets/${c.id}/strategies'),
                icon: const Icon(Icons.tune),
                label: Text(l.zStrategiesTitle),
              ),
              gap(),
            ],
            SectionCard(
              title: l.labwMembersTitle,
              child: c.empty
                  ? Text(l.labwNoEligible, style: TextStyle(color: Tok.mutedOf(context)))
                  : Column(children: [for (final m in d.members) _MemberRow(m)]),
            ),
            if (!c.empty) ...[gap(), _LabTrades(id: id)],
            const SourceText('/api/mobile/v1/lab/wallets/{id} (lab_wallet_members, lab_trades)'),
          ];
        },
      ),
    );
  }
}

class _MemberRow extends StatelessWidget {
  const _MemberRow(this.m);
  final LabMember m;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final live = m.signal == 'live';
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(m.name, style: const TextStyle(fontWeight: FontWeight.w600)),
        const SizedBox(height: 2),
        Wrap(spacing: Tok.s12, runSpacing: 2, children: [
          Text(l.labwWin(pct(m.winPct, digits: 1)), style: TextStyle(color: Tok.mutedOf(context), fontSize: 13)),
          Text(l.labwTrades(m.trades), style: TextStyle(color: Tok.mutedOf(context), fontSize: 13)),
          Text(l.labwNet(num2(m.netR, digits: 1)), style: TextStyle(color: Tok.signOf(context, m.netR), fontSize: 13)),
          Text(l.labwPaper(m.paperTrades, money(m.paperPnl)), style: TextStyle(color: Tok.mutedOf(context), fontSize: 13)),
        ]),
        const SizedBox(height: 2),
        Row(children: [
          Icon(live ? Icons.sensors : Icons.sensors_off, size: 14, color: live ? Tok.goodOf(context) : Tok.mutedOf(context)),
          const SizedBox(width: 4),
          Flexible(
            child: Text(
              live ? l.labwSignalLive : (m.signal.startsWith('paused') ? l.labwSignalPaused : l.labwSignalNone),
              style: TextStyle(fontSize: 12, color: live ? Tok.goodOf(context) : Tok.mutedOf(context)),
            ),
          ),
        ]),
        const Divider(height: 14),
      ]),
    );
  }
}

class _LabEquityCard extends ConsumerWidget {
  const _LabEquityCard({required this.id});
  final String id;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final eq = ref.watch(labEquityProvider(id));
    return SectionCard(
      title: l.labwEquityTitle,
      child: eq.when(
        loading: () => const SizedBox(height: 120, child: Center(child: CircularProgressIndicator())),
        error: (e, _) => Text(e is AppError ? e.message(l) : l.errUnknown),
        data: (d) => d.data.points.length < 2
            ? Text(l.labwEquityWaiting, style: TextStyle(color: Tok.mutedOf(context)))
            : TimeChart(
                name: l.labwEquityTitle,
                series: [ChartSeries(id, d.data.points, Theme.of(context).colorScheme.primary, fill: true)],
                yFormat: (v) => money(v),
              ),
      ),
    );
  }
}

/// Pause / resume NEW paper entries of this LAB wallet (owner control: confirm -> fresh PIN/biometric -> server allow-list).
class _PauseButton extends ConsumerStatefulWidget {
  const _PauseButton({required this.card});
  final LabWalletCard card;
  @override
  ConsumerState<_PauseButton> createState() => _PauseButtonState();
}

class _PauseButtonState extends ConsumerState<_PauseButton> {
  bool _busy = false;

  Future<void> _go() async {
    final l = L.of(context);
    final c = widget.card;
    final pause = !c.paused;
    final ok = await showDialog<bool>(
      context: context,
      builder: (d) => AlertDialog(
        title: Text(pause ? l.labwPauseTitle(c.id) : l.labwResumeTitle(c.id)),
        content: Text(pause ? l.labwPauseBody : l.labwResumeBody),
        actions: [
          TextButton(onPressed: () => Navigator.pop(d, false), child: Text(l.cancel)),
          FilledButton(onPressed: () => Navigator.pop(d, true), child: Text(pause ? l.labwPause : l.labwResume)),
        ],
      ),
    );
    if (ok != true || !mounted) return;
    final proof = await confirmOwner(context, ref);
    if (proof == null || !mounted) return;
    setState(() => _busy = true);
    final messenger = ScaffoldMessenger.of(context);
    try {
      await ref.read(controlProvider).run(pause ? 'lab_pause' : 'lab_resume', c.id, proof);
      messenger.showSnackBar(SnackBar(content: Text(pause ? l.labwPausedOk(c.id) : l.labwResumedOk(c.id))));
      ref.invalidate(labWalletProvider(c.id));
      ref.invalidate(labWalletsProvider);
    } on AppError catch (e) {
      messenger.showSnackBar(SnackBar(content: Text(l.controlFailed(e.message(l)))));
    } catch (_) {
      messenger.showSnackBar(SnackBar(content: Text(l.controlFailed(l.errUnknown))));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final pause = !widget.card.paused;
    return OutlinedButton.icon(
      onPressed: _busy ? null : _go,
      icon: _busy
          ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2))
          : Icon(pause ? Icons.pause_circle_outline : Icons.play_circle_outline),
      label: Text(pause ? l.labwPause : l.labwResume),
    );
  }
}

class _LabTrades extends ConsumerStatefulWidget {
  const _LabTrades({required this.id});
  final String id;
  @override
  ConsumerState<_LabTrades> createState() => _LabTradesState();
}

class _LabTradesState extends ConsumerState<_LabTrades> {
  final _items = <Position>[];
  int _page = 0;
  bool _more = true, _loading = false;
  AppError? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (_loading || !_more) return;
    setState(() => _loading = true);
    try {
      final p = (await ref.read(repoProvider).labTrades(widget.id, _page + 1)).data;
      if (!mounted) return;
      setState(() {
        _items.addAll(p.items);
        _page = p.page;
        _more = p.hasMore;
        _error = null;
      });
    } on AppError catch (e) {
      if (mounted) setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return SectionCard(
      title: l.labwTradesTitle,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        if (_items.isEmpty && !_loading && _error == null) Text(l.labwNoTrades, style: TextStyle(color: Tok.mutedOf(context))),
        for (final t in _items)
          ListTile(
            contentPadding: EdgeInsets.zero,
            dense: true,
            title: Text('${t.symbol} · ${t.side}'),
            subtitle: Text('${price(t.entry)} → ${price(t.exit)} · ${utcPkt(t.raw['closed_at']?.toString() ?? '')}'),
            trailing: Text(money(t.pnl), style: TextStyle(color: Tok.signOf(context, t.pnl), fontWeight: FontWeight.w700)),
            onTap: () => showNoteSheet(context, ref, noteRef('lab', t.raw), '${t.symbol} · ${t.side}'),
          ),
        if (_error != null) Text(_error!.message(l), style: TextStyle(color: Tok.badOf(context))),
        if (_loading) const Padding(padding: EdgeInsets.all(8), child: Center(child: CircularProgressIndicator())),
        if (_more && !_loading && _items.isNotEmpty) TextButton(onPressed: _load, child: Text(l.labwLoadMore)),
      ]),
    );
  }
}
