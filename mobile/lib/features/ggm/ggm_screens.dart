import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/errors.dart';
import '../../core/theme.dart';
import '../../data/ggm.dart';
import '../../data/grand.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/charts.dart';
import '../../widgets/common.dart';
import '../../widgets/grand_widgets.dart';
import '../lab/lab_wallets_screen.dart';
import '../lock/lock_screen.dart';

/// GGM Phase 4 (app): edge card + performance strip on Home (R6, P1), scorecard (R1), leaderboard (T5), heatmap (T9), alerts & errors
/// (W8), trade replay (T4), custom LAB wallets list / create / detail with per-strategy pause / resume (M1), paired devices (M6).
/// Read-only except the owner controls, which go through confirm dialog -> fresh PIN / fingerprint -> server allow-list. PAPER ONLY.

String sPct(num? v, {int digits = 2}) => v == null ? '--' : '${v >= 0.005 ? '+' : ''}${pct(v, digits: digits)}';
String sMoney(num? v) => v == null ? '--' : '${v >= 0.005 ? '+' : ''}${money(v)}';

class FewBadge extends StatelessWidget {
  const FewBadge({super.key});
  @override
  Widget build(BuildContext context) {
    final c = Tok.warnOf(context);
    return Container(
      margin: const EdgeInsets.only(top: 4),
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
      decoration: BoxDecoration(color: c.withValues(alpha: 0.14), borderRadius: BorderRadius.circular(20)),
      child: Text(L.of(context).zFew, style: TextStyle(color: c, fontSize: 11, fontWeight: FontWeight.w700)),
    );
  }
}

// ------------------------------------------------------------------ R6 edge card (Home)
class EdgeCard extends ConsumerWidget {
  const EdgeCard({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final v = ref.watch(ggmEdgeProvider);
    final e = v.valueOrNull?.data;
    if (e == null) return const SizedBox.shrink();
    final lab = e.d('lab_after_fees_pct');
    return SectionCard(
      title: l.zEdgeTitle,
      trailing: TextButton(onPressed: () => context.push('/research/scorecard'), child: Text(l.zScorecard)),
      child: TileGrid(minTile: 140, children: [
        StatTile(label: l.zPass, value: '${e.i('passing')}/${e.i('total')}', icon: Icons.verified_outlined),
        StatTile(label: l.zForwardDay(e.i('forward_day'), e.i('forward_days_total', 90)).split(':').first,
            value: '${e.i('forward_day')}/${e.i('forward_days_total', 90)}', icon: Icons.timeline),
        StatTile(label: l.zLabAfterFees, value: sPct(lab, digits: 3), color: Tok.signOf(context, lab), icon: Icons.science_outlined),
      ]),
    );
  }
}

// ------------------------------------------------------------------ P1 performance strip (Home)
class PerfStrip extends ConsumerStatefulWidget {
  const PerfStrip({super.key});
  @override
  ConsumerState<PerfStrip> createState() => _PerfStripState();
}

class _PerfStripState extends ConsumerState<PerfStrip> {
  String period = '7d';

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final d = ref.watch(ggmPerfProvider).valueOrNull?.data;
    if (d == null) return const SizedBox.shrink();
    final labels = {'today': l.zToday, 'yesterday': l.zYesterday, '7d': l.z7d, '15d': l.z15d, '1m': l.z1m};
    return SectionCard(
      title: l.zPerfTitle,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Wrap(spacing: 6, runSpacing: 6, children: [
          for (final p in labels.entries)
            ChoiceChip(
              label: Text(p.value),
              selected: period == p.key,
              onSelected: (_) {
                tapHaptic();
                setState(() => period = p.key);
              },
            ),
        ]),
        gap(),
        for (final r in d.l('rows')) ...[
          _PerfRow(row: r, period: period),
          const Divider(height: 18),
        ],
        Text(l.zSeparate, style: TextStyle(fontSize: 12, color: Tok.mutedOf(context))),
      ]),
    );
  }
}

class _PerfRow extends StatelessWidget {
  const _PerfRow({required this.row, required this.period});
  final J row;
  final String period;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final p = row.o('periods').o(period);
    final muted = TextStyle(fontSize: 12, color: Tok.mutedOf(context));
    final fwd = row.s('row') == 'FORWARD';
    final net = fwd ? p.d('ret_pct') : p.d('net_pnl');
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text(row.s('label'), style: const TextStyle(fontWeight: FontWeight.w600)),
      const SizedBox(height: 2),
      Text(fwd ? sPct(net) : '${sMoney(net)}  (${sPct(p.d('ret_pct'))})',
          style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700, color: Tok.signOf(context, net))),
      if (!fwd)
        Text(l.zTradesLine(p.i('trades'), p.has('win_pct') ? pct(p.d('win_pct')) : '--', fmtNum(p.d('rr')), fmtNum(p.d('pf'))), style: muted),
      Text('${l.zPrevDelta(fwd ? sPct(p.d('delta')) : sMoney(p.d('delta')))} · ${l.zVsBtc(sPct(fwd ? p.d('btc_pct') : p.d('vs_btc_pct')))}', style: muted),
      if (!fwd && p.b('few')) const FewBadge(),
      if (row.raw('wallets').isNotEmpty)
        Theme(
          data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
          child: ExpansionTile(
            tilePadding: EdgeInsets.zero,
            title: Text(l.zPerWallet, style: const TextStyle(fontSize: 13)),
            children: [
              for (final w in row.l('wallets'))
                KV(w.s('wallet_id'), '${sMoney(w.o('periods').o(period).d('net_pnl'))} · ${w.o('periods').o(period).i('trades')}',
                    color: Tok.signOf(context, w.o('periods').o(period).d('net_pnl'))),
            ],
          ),
        ),
    ]);
  }
}

// ------------------------------------------------------------------ R1 scorecard
class ScorecardScreen extends ConsumerWidget {
  const ScorecardScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    Widget row(J r, int i) {
      final a = r.o('after');
      return ListTile(
        contentPadding: EdgeInsets.zero,
        dense: true,
        title: Text('${i + 1}. ${r.s('name')}', maxLines: 2, overflow: TextOverflow.ellipsis),
        subtitle: Text('${r.s('timeframe')} · ${a.i('trades', a.i('rebalances'))} trades · PF ${fmtNum(a.d('pf'))} · DD ${pct(a.d('max_dd_pct'))}\n'
            '${l.zBeforeAfter(sPct(r.d('before_total_pct')), sPct(a.d('total_pct')))}'),
        isThreeLine: true,
        trailing: VerdictChip(r.s('verdict', '?')),
      );
    }

    return Scaffold(
      appBar: AppBar(title: Text(l.zScorecard)),
      body: AsyncBody<J>(
        value: ref.watch(ggmScorecardProvider),
        onRefresh: () => ref.refresh(ggmScorecardProvider.future),
        builder: (c, d) => [
          ResearchNote(l.zScorecardNote),
          gap(),
          Text(l.zPassOf(d.i('passing'), d.i('total')), style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700)),
          gap(),
          SectionCard(title: l.zDailyGroup, child: Column(children: [for (final e in d.l('daily').asMap().entries) row(e.value, e.key)])),
          gap(),
          SectionCard(title: l.zLibraryGroup, child: Column(children: [for (final e in d.l('library').asMap().entries) row(e.value, e.key)])),
          gap(),
          SectionCard(
            title: '${l.zFeeKillers} (${d.l('fee_killers').length})',
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(l.zFeeKillersSub, style: TextStyle(color: Tok.mutedOf(context), fontSize: 12)),
              for (final k in d.l('fee_killers'))
                KV(k.s('name'), l.zBeforeAfter(sPct(k.d('before_pct')), sPct(k.d('after_pct'))), color: Tok.badOf(context)),
            ]),
          ),
          const SourceText('/api/mobile/v1/ggm/scorecard (docs/research/SCORECARD.md)'),
        ],
      ),
    );
  }
}

// ------------------------------------------------------------------ T5 leaderboard
class LeaderboardScreen extends ConsumerStatefulWidget {
  const LeaderboardScreen({super.key});
  @override
  ConsumerState<LeaderboardScreen> createState() => _LeaderboardScreenState();
}

class _LeaderboardScreenState extends ConsumerState<LeaderboardScreen> {
  String win = '30d';
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.zLeaderboard)),
      body: AsyncBody<J>(
        value: ref.watch(ggmLeaderboardProvider),
        onRefresh: () => ref.refresh(ggmLeaderboardProvider.future),
        builder: (c, d) {
          final rows = d.o('windows').l(win);
          final names = d.o('names');
          return [
            ResearchNote(l.zNotAdvice),
            gap(),
            Wrap(spacing: 6, children: [
              for (final w in ['7d', '30d', '90d']) ChoiceChip(label: Text(w), selected: win == w, onSelected: (_) => setState(() => win = w)),
            ]),
            gap(),
            if (rows.isEmpty) Text(l.empty, style: TextStyle(color: Tok.mutedOf(context))),
            for (final e in rows.asMap().entries)
              Card(
                margin: const EdgeInsets.only(bottom: Tok.s8),
                child: ListTile(
                  title: Text('${e.key + 1}. ${names.s(e.value.s('strategy_id'), e.value.s('strategy_id'))}', maxLines: 2, overflow: TextOverflow.ellipsis),
                  subtitle: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text('${e.value.s('source')} · ${l.zTradesLine(e.value.i('trades'), e.value.has('win_pct') ? pct(e.value.d('win_pct')) : '--', fmtNum(e.value.d('rr')), fmtNum(e.value.d('pf')))}'),
                    if (e.value.b('few')) const FewBadge(),
                  ]),
                  trailing: Text(sMoney(e.value.d('net_pnl')), style: TextStyle(fontWeight: FontWeight.w700, color: Tok.signOf(context, e.value.d('net_pnl')))),
                ),
              ),
            Text(l.zSeparate, style: TextStyle(fontSize: 12, color: Tok.mutedOf(context))),
          ];
        },
      ),
    );
  }
}

// ------------------------------------------------------------------ T9 heatmap
class HeatmapScreen extends ConsumerWidget {
  const HeatmapScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.zHeatmap)),
      body: AsyncBody<J>(
        value: ref.watch(ggmHeatmapProvider),
        onRefresh: () => ref.refresh(ggmHeatmapProvider.future),
        builder: (c, d) => [
          for (final r in d.l('rows'))
            SectionCard(
              title: r.s('label'),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                if (r.o('months').m.isEmpty) Text(l.empty, style: TextStyle(color: Tok.mutedOf(context))),
                Wrap(spacing: 6, runSpacing: 6, children: [
                  for (final m in (r.o('months').m.keys.toList()..sort()))
                    _HeatCell(month: m, cell: r.o('months').o(m)),
                ]),
                if (r.has('streaks')) ...[
                  gap(Tok.s8),
                  Text(l.zStreaks(r.o('streaks').i('longest_win'), r.o('streaks').i('longest_loss')),
                      style: TextStyle(fontSize: 12, color: Tok.mutedOf(context))),
                ],
              ]),
            ),
          Text(l.zSeparate, style: TextStyle(fontSize: 12, color: Tok.mutedOf(context))),
        ],
      ),
    );
  }
}

class _HeatCell extends StatelessWidget {
  const _HeatCell({required this.month, required this.cell});
  final String month;
  final J cell;
  @override
  Widget build(BuildContext context) {
    final v = cell.d('ret_pct');
    final a = v == null ? 0.0 : (v.abs() / 5).clamp(0.08, 1.0);
    final base = v == null ? Tok.mutedOf(context) : (v >= 0 ? Tok.goodOf(context) : Tok.badOf(context));
    return Semantics(
      label: '$month ${sPct(v)}',
      excludeSemantics: true,
      child: Container(
        width: 92,
        padding: const EdgeInsets.all(8),
        decoration: BoxDecoration(color: base.withValues(alpha: 0.10 + 0.35 * a), borderRadius: BorderRadius.circular(10)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(month, style: const TextStyle(fontSize: 11)),
          Text('${sPct(v)}${cell.b('few') ? ' ⚠' : ''}', style: const TextStyle(fontWeight: FontWeight.w700)),
        ]),
      ),
    );
  }
}

// ------------------------------------------------------------------ W8 alerts & errors
class GgmAlertsScreen extends ConsumerStatefulWidget {
  const GgmAlertsScreen({super.key});
  @override
  ConsumerState<GgmAlertsScreen> createState() => _GgmAlertsScreenState();
}

class _GgmAlertsScreenState extends ConsumerState<GgmAlertsScreen> {
  String kind = 'all';
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final hi = ref.watch(prefsStateProvider.notifier).hinglish;
    return Scaffold(
      appBar: AppBar(title: Text(l.zAlertsTitle)),
      body: AsyncBody<J>(
        value: ref.watch(ggmAlertsProvider),
        onRefresh: () => ref.refresh(ggmAlertsProvider.future),
        builder: (c, d) {
          final counts = d.o('counts').m;
          final items = d.l('items').where((e) => kind == 'all' || e.s('kind') == kind).toList();
          return [
            Wrap(spacing: 6, runSpacing: 6, children: [
              ChoiceChip(label: Text(l.zAll), selected: kind == 'all', onSelected: (_) => setState(() => kind = 'all')),
              for (final k in counts.keys) ChoiceChip(label: Text('$k (${counts[k]})'), selected: kind == k, onSelected: (_) => setState(() => kind = k)),
            ]),
            gap(),
            if (items.isEmpty) Text(l.empty, style: TextStyle(color: Tok.mutedOf(context))),
            for (final e in items)
              Card(
                margin: const EdgeInsets.only(bottom: Tok.s8),
                child: ListTile(
                  leading: Icon(
                      e.s('level') == 'bad'
                          ? Icons.error_outline
                          : e.s('level') == 'warn'
                              ? Icons.warning_amber
                              : Icons.info_outline,
                      color: e.s('level') == 'bad' ? Tok.badOf(context) : (e.s('level') == 'warn' ? Tok.warnOf(context) : Tok.mutedOf(context))),
                  title: Text(e.s('title'), maxLines: 3, overflow: TextOverflow.ellipsis),
                  subtitle: Text('${utcPkt(e.s('at'))} · ${e.s('status')}\n${hi ? e.s('explain_hi') : e.s('explain_en')}'),
                  isThreeLine: true,
                ),
              ),
            Text(l.paperOnly, style: TextStyle(fontSize: 12, color: Tok.mutedOf(context))),
          ];
        },
      ),
    );
  }
}

// ------------------------------------------------------------------ T4 trade replay
class TradeReplayScreen extends ConsumerWidget {
  const TradeReplayScreen({super.key, required this.id});
  final String id;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.zReplay)),
      body: AsyncBody<J>(
        value: ref.watch(ggmReplayProvider(id)),
        onRefresh: () => ref.refresh(ggmReplayProvider(id).future),
        builder: (c, r) {
          final candles = <Candle>[
            for (final x in r.l('candles'))
              if (DateTime.tryParse(x.s('t')) != null)
                Candle(DateTime.parse(x.s('t')).toUtc(), x.d('o') ?? 0, x.d('h') ?? 0, x.d('l') ?? 0, x.d('c') ?? 0),
          ];
          return [
            Text('${r.s('symbol')} · ${r.s('side')} · ${r.s('timeframe')}', style: Theme.of(context).textTheme.titleLarge),
            Text('${r.s('source')} ${r.s('wallet_id')}', style: TextStyle(color: Tok.mutedOf(context))),
            gap(),
            SectionCard(child: candles.length > 1 ? CandleView(candles: candles) : Text(l.zNoCandles, style: TextStyle(color: Tok.mutedOf(context)))),
            gap(),
            SectionCard(
              child: Column(children: [
                KV(l.zEntry, '${price(r.d('entry_price'))} · ${utcPkt(r.s('opened_at'))}'),
                KV(l.zExit, '${price(r.d('exit_price'))} · ${utcPkt(r.s('closed_at'))}'),
                KV(l.zStopTarget, '${price(r.d('stop_loss'))} / ${price(r.d('take_profit'))}'),
                KV('P&L', sMoney(r.d('pnl')), color: Tok.signOf(context, r.d('pnl'))),
                KV(l.zWhyOpen, r.s('entry_reason', '--')),
                KV(l.zWhyClose, r.s('exit_reason', '--')),
              ]),
            ),
            ResearchNote(r.s('note')),
          ];
        },
      ),
    );
  }
}

// ------------------------------------------------------------------ M1 custom LAB wallets
class CustomLabScreen extends ConsumerWidget {
  const CustomLabScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final hi = ref.watch(prefsStateProvider.notifier).hinglish;
    return Scaffold(
      appBar: AppBar(title: Text(l.zCustomLab)),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => context.push('/lab/custom/new'),
        icon: const Icon(Icons.add),
        label: Text(l.zNewLab),
      ),
      body: AsyncBody<J>(
        value: ref.watch(ggmLabProvider),
        onRefresh: () => ref.refresh(ggmLabProvider.future),
        builder: (c, d) => [
          LabDisclaimer(hi ? d.s('disclaimer_hi') : d.s('disclaimer_en')),
          gap(),
          if (d.l('custom').isEmpty) Text(l.zNoCustom, style: TextStyle(color: Tok.mutedOf(context))),
          for (final w in d.l('custom')) _LabCardTile(w: w, onTap: () => context.push('/lab/custom/${w.s('id')}')),
          gap(),
          Text('${d.i('count')} wallets · ${d.o('counts').i('custom')}/${d.i('max_custom', 10)} custom', style: TextStyle(color: Tok.mutedOf(context), fontSize: 12)),
          const SizedBox(height: 80),
        ],
      ),
    );
  }
}

class _LabCardTile extends StatelessWidget {
  const _LabCardTile({required this.w, required this.onTap});
  final J w;
  final VoidCallback onTap;
  @override
  Widget build(BuildContext context) => Card(
        margin: const EdgeInsets.only(bottom: Tok.s8),
        child: ListTile(
          onTap: () {
            tapHaptic();
            onTap();
          },
          title: Text(w.s('name')),
          subtitle: Text('${money(w.d('equity'))} · ${sMoney(w.d('pnl'))} · ${w.i('members')} strategies · ${w.i('open_positions')}/${w.i('closed_trades')}'),
          trailing: LabStatusChip(w.s('status')),
        ),
      );
}

class NewCustomLabScreen extends ConsumerStatefulWidget {
  const NewCustomLabScreen({super.key});
  @override
  ConsumerState<NewCustomLabScreen> createState() => _NewCustomLabScreenState();
}

class _NewCustomLabScreenState extends ConsumerState<NewCustomLabScreen> {
  final _name = TextEditingController();
  final _bal = TextEditingController(text: '100');
  final _q = TextEditingController();
  final _chosen = <String>{};
  String? _err;
  bool _busy = false;

  @override
  void dispose() {
    _name.dispose();
    _bal.dispose();
    _q.dispose();
    super.dispose();
  }

  Future<void> _create() async {
    final l = L.of(context);
    final name = _name.text.trim();
    final bal = double.tryParse(_bal.text.trim());
    final e = labNameProblem(name) != null ? l.zErrName : (!labBalanceOk(bal) ? l.zErrBalance : (_chosen.isEmpty ? l.zErrStrategies : null));
    setState(() => _err = e);
    if (e != null) return;
    final ok = await showDialog<bool>(
      context: context,
      builder: (d) => AlertDialog(
        title: Text(l.zNewLab),
        content: Text('${l.zCreateConfirm(name, bal!.toStringAsFixed(0), _chosen.length)}\n\n${l.zLabWarning}'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(d, false), child: Text(l.cancel)),
          FilledButton(onPressed: () => Navigator.pop(d, true), child: Text(l.zCreate)),
        ],
      ),
    );
    if (ok != true || !mounted) return;
    final proof = await confirmOwner(context, ref);
    if (proof == null || !mounted) return;
    setState(() => _busy = true);
    final messenger = ScaffoldMessenger.of(context);
    try {
      await ref.read(controlProvider).createCustomLab(name, bal!, _chosen.toList(), 'none', reauth: proof);
      messenger.showSnackBar(SnackBar(content: Text(l.zCreated)));
      ref.invalidate(ggmLabProvider);
      if (mounted) context.pop();
    } on AppError catch (err) {
      final code = err.code ?? '';
      setState(() => _err = code.startsWith('invalid_input:name')
          ? l.zErrName
          : code.startsWith('invalid_input:start_balance')
              ? l.zErrBalance
              : code.startsWith('invalid_input:strategies')
                  ? l.zErrStrategies
                  : l.controlFailed(err.message(l)));
    } catch (_) {
      setState(() => _err = l.controlFailed(l.errUnknown));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final st = ref.watch(ggmLabStrategiesProvider);
    final q = _q.text.trim().toLowerCase();
    return Scaffold(
      appBar: AppBar(title: Text(l.zNewLab)),
      body: ListView(padding: const EdgeInsets.all(Tok.s16), children: [
        LabDisclaimer(l.zLabWarning),
        gap(),
        TextField(controller: _name, maxLength: 40, decoration: InputDecoration(labelText: l.zName), autocorrect: false),
        TextField(controller: _bal, keyboardType: const TextInputType.numberWithOptions(decimal: true), decoration: InputDecoration(labelText: l.zBalance)),
        gap(),
        Text(l.zPickStrategies(_chosen.length), style: const TextStyle(fontWeight: FontWeight.w600)),
        TextField(controller: _q, decoration: InputDecoration(labelText: l.zSearch, prefixIcon: const Icon(Icons.search)), onChanged: (_) => setState(() {})),
        st.when(
          loading: () => const Padding(padding: EdgeInsets.all(16), child: Center(child: CircularProgressIndicator())),
          error: (e, _) => Text(e is AppError ? e.message(l) : l.errUnknown),
          data: (d) => Column(children: [
            for (final s in d.data.l('strategies').where((s) => q.isEmpty || '${s.s('short')} ${s.s('name')} ${s.s('verdict')}'.toLowerCase().contains(q)))
              CheckboxListTile(
                contentPadding: EdgeInsets.zero,
                value: _chosen.contains(s.s('id')),
                onChanged: (v) => setState(() => v == true ? _chosen.add(s.s('id')) : _chosen.remove(s.s('id'))),
                title: Text('${s.s('short')} ${s.s('name')}', maxLines: 2, overflow: TextOverflow.ellipsis),
                subtitle: Text('${s.s('verdict')} · win ${s.has('backtest_win_pct') ? pct(s.d('backtest_win_pct')) : '--'} · ${s.s('backtest_trades', '--')} trades'),
              ),
          ]),
        ),
        if (_err != null)
          Padding(padding: const EdgeInsets.symmetric(vertical: 8), child: Text(_err!, style: TextStyle(color: Tok.badOf(context), fontWeight: FontWeight.w600))),
        gap(),
        FilledButton.icon(
          onPressed: _busy ? null : _create,
          icon: _busy ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2)) : const Icon(Icons.add),
          label: Text(l.zCreate),
        ),
        gap(Tok.s24),
      ]),
    );
  }
}

/// LAB detail through /ggm/lab/{id}: works for LAB-1..5 and custom wallets; adds the per-strategy controls.
class GgmLabDetailScreen extends ConsumerWidget {
  const GgmLabDetailScreen({super.key, required this.id});
  final String id;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final hi = ref.watch(prefsStateProvider.notifier).hinglish;
    return Scaffold(
      appBar: AppBar(title: Text(id)),
      body: AsyncBody<J>(
        value: ref.watch(ggmLabDetailProvider(id)),
        onRefresh: () => ref.refresh(ggmLabDetailProvider(id).future),
        builder: (c, d) {
          final s = d.o('stats');
          final pts = [
            for (final p in d.l('equity_curve'))
              if (DateTime.tryParse(p.s('t')) != null && p.d('equity') != null) Point(DateTime.parse(p.s('t')).toUtc(), p.d('equity')!),
          ];
          return [
            Row(children: [
              Expanded(child: Text(d.s('name'), style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w700))),
              LabStatusChip(d.s('status')),
            ]),
            Text(d.s('rule'), style: TextStyle(color: Tok.mutedOf(context))),
            gap(),
            LabDisclaimer(hi ? d.s('disclaimer_hi') : d.s('disclaimer_en')),
            gap(),
            TileGrid(children: [
              StatTile(label: l.labwEquity, value: money(d.d('equity')), icon: Icons.account_balance_wallet_outlined),
              StatTile(label: l.labwPnl, value: sMoney(d.d('pnl')), color: Tok.signOf(context, d.d('pnl')), icon: Icons.trending_up),
              StatTile(label: 'Win %', value: s.has('win_pct') ? pct(s.d('win_pct')) : '--', icon: Icons.percent),
              StatTile(label: 'Max DD', value: pct(d.d('max_drawdown_pct')), icon: Icons.south_east),
              StatTile(label: 'PF', value: fmtNum(s.d('profit_factor')), icon: Icons.balance),
              StatTile(label: 'Fees', value: money(s.d('fees')), icon: Icons.receipt_long_outlined),
            ]),
            gap(),
            if (pts.length > 1)
              SectionCard(
                title: l.labwEquityTitle,
                child: TimeChart(name: l.labwEquityTitle, series: [ChartSeries(id, pts, Theme.of(context).colorScheme.primary, fill: true)], yFormat: (v) => money(v)),
              ),
            gap(),
            SectionCard(
              title: l.zStrategiesTitle,
              child: Column(children: [for (final m in d.l('members')) StrategyControlRow(walletId: id, m: m)]),
            ),
            gap(),
            SectionCard(
              title: l.labwTradesTitle,
              child: Column(children: [
                if (d.l('open').isEmpty) Text(l.labwNoTrades, style: TextStyle(color: Tok.mutedOf(context))),
                for (final p in d.l('open'))
                  ListTile(
                    contentPadding: EdgeInsets.zero,
                    dense: true,
                    title: Text('${p.s('symbol')} · ${p.s('side')}'),
                    subtitle: Text('${price(p.d('entry_price'))} · SL ${price(p.d('stop_loss'))} · TP ${price(p.d('take_profit'))}'),
                    trailing: Text(sMoney(p.d('unrealized_pnl')), style: TextStyle(color: Tok.signOf(context, p.d('unrealized_pnl')))),
                    onTap: () => context.push('/replay/${p.s('id')}'),
                  ),
              ]),
            ),
            const SourceText('/api/mobile/v1/ggm/lab/{id}'),
          ];
        },
      ),
    );
  }
}

/// One member strategy with its status (Active / Manually paused / Auto-paused by decay monitor + reason) and a pause / resume button.
class StrategyControlRow extends ConsumerStatefulWidget {
  const StrategyControlRow({super.key, required this.walletId, required this.m});
  final String walletId;
  final J m;
  @override
  ConsumerState<StrategyControlRow> createState() => _StrategyControlRowState();
}

class _StrategyControlRowState extends ConsumerState<StrategyControlRow> {
  bool _busy = false;

  Future<void> _go() async {
    final l = L.of(context);
    final m = widget.m;
    final pause = m.s('status') == 'active';
    final decay = !pause && m.s('status') == 'decay';
    final ok = await showDialog<bool>(
      context: context,
      builder: (d) => AlertDialog(
        title: Text(pause ? l.zPauseStrategy(widget.walletId) : l.zResumeStrategy(widget.walletId)),
        content: Text(decay ? l.zDecayResumeBody(m.s('status_reason')) : (pause ? l.zPauseStrategyBody : m.s('name'))),
        actions: [
          TextButton(onPressed: () => Navigator.pop(d, false), child: Text(l.cancel)),
          FilledButton(onPressed: () => Navigator.pop(d, true), child: Text(pause ? l.zPause : l.zResume)),
        ],
      ),
    );
    if (ok != true || !mounted) return;
    final proof = await confirmOwner(context, ref);
    if (proof == null || !mounted) return;
    setState(() => _busy = true);
    final messenger = ScaffoldMessenger.of(context);
    try {
      await ref.read(controlProvider).strategy(widget.walletId, m.s('strategy_id'), pause: pause, confirmDecay: decay, reauth: proof);
      messenger.showSnackBar(SnackBar(content: Text(l.zDone)));
      ref.invalidate(ggmLabDetailProvider(widget.walletId));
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
    final m = widget.m;
    final st = m.s('status');
    final (txt, c) = switch (st) {
      'manual' => (l.zStManual, Tok.warnOf(context)),
      'decay' => (l.zStDecay, Tok.badOf(context)),
      _ => (l.zStActive, Tok.goodOf(context)),
    };
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Row(children: [
          Expanded(child: Text(m.s('name'), style: const TextStyle(fontWeight: FontWeight.w600), maxLines: 2, overflow: TextOverflow.ellipsis)),
          TextButton(onPressed: _busy ? null : _go, child: Text(st == 'active' ? l.zPause : l.zResume)),
        ]),
        Wrap(spacing: Tok.s12, runSpacing: 2, children: [
          Text(txt, style: TextStyle(color: c, fontSize: 12, fontWeight: FontWeight.w700)),
          Text('${m.s('verdict')} · win ${m.has('backtest_win_pct') ? pct(m.d('backtest_win_pct')) : '--'} · ${m.s('backtest_trades', '--')} bt',
              style: TextStyle(color: Tok.mutedOf(context), fontSize: 12)),
          Text('${m.i('paper_trades')} paper · ${sMoney(m.d('paper_pnl'))}', style: TextStyle(color: Tok.signOf(context, m.d('paper_pnl')), fontSize: 12)),
        ]),
        if (m.s('status_reason').isNotEmpty) Text(m.s('status_reason'), style: TextStyle(color: Tok.mutedOf(context), fontSize: 11)),
        const Divider(height: 14),
      ]),
    );
  }
}

// ------------------------------------------------------------------ M6 devices
class DevicesScreen extends ConsumerWidget {
  const DevicesScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.zDevices)),
      body: AsyncBody<J>(
        value: ref.watch(ggmDevicesProvider),
        onRefresh: () => ref.refresh(ggmDevicesProvider.future),
        builder: (c, d) => [
          Text(l.zDevicesSub, style: TextStyle(color: Tok.mutedOf(context))),
          gap(),
          for (final x in d.l('devices'))
            Card(
              margin: const EdgeInsets.only(bottom: Tok.s8),
              child: ListTile(
                leading: Icon(x.b('revoked') ? Icons.phonelink_erase : Icons.smartphone),
                title: Text(x.s('name')),
                subtitle: Text(l.zLastSeen(x.s('last_seen').isEmpty ? '--' : utcPkt(x.s('last_seen')))),
                trailing: x.b('revoked')
                    ? Text(l.zRevoked, style: TextStyle(color: Tok.mutedOf(context)))
                    : (x.b('stale') ? Text(l.zStale, style: TextStyle(color: Tok.warnOf(context), fontWeight: FontWeight.w700)) : null),
              ),
            ),
        ],
      ),
    );
  }
}

/// Entry list for the GGM research screens (shown inside the research hub).
class GgmResearchLinks extends StatelessWidget {
  const GgmResearchLinks({super.key});
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final items = [
      (Icons.list_alt, l.zScorecard, l.zScorecardSub, '/research/scorecard'),
      (Icons.leaderboard_outlined, l.zLeaderboard, l.zLeaderboardSub, '/research/leaderboard'),
      (Icons.grid_view, l.zHeatmap, l.zHeatmapSub, '/research/heatmap'),
    ];
    return Column(children: [
      for (final it in items)
        Card(
          margin: const EdgeInsets.only(bottom: Tok.s8),
          child: ListTile(
            leading: Icon(it.$1),
            title: Text(it.$2),
            subtitle: Text(it.$3, maxLines: 2, overflow: TextOverflow.ellipsis),
            trailing: const Icon(Icons.chevron_right),
            onTap: () {
              tapHaptic();
              context.push(it.$4);
            },
          ),
        ),
    ]);
  }
}
