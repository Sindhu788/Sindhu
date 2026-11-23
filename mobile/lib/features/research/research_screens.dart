import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme.dart';
import '../../data/grand.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/charts.dart';
import '../../widgets/common.dart';
import '../../widgets/grand_widgets.dart';
import '../ggm/ggm_screens.dart';
import 'export.dart';

/// Grand plan research + risk screens (read-only). Every screen: pull to refresh, "last updated", offline cache, explain buttons.
class ResearchHubScreen extends ConsumerWidget {
  const ResearchHubScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final items = [
      (Icons.verified_outlined, l.gIntegrity, l.gIntegritySub, '/research/integrity'),
      (Icons.assignment_turned_in_outlined, l.gPrereg, l.gPreregSub, '/research/prereg'),
      (Icons.health_and_safety_outlined, l.gHealthCards, l.gHealthCardsSub, '/research/health'),
      (Icons.timeline, l.gForward, l.gForwardSub, '/research/forward'),
      (Icons.checklist, l.gReadiness, l.gReadinessSub, '/research/readiness'),
      (Icons.shield_outlined, l.gRisk, l.gRiskSub, '/research/risk'),
      (Icons.menu_book_outlined, l.gLedger, l.gLedgerSub, '/research/ledger'),
      (Icons.compare_arrows, l.gCompare, l.gCompareSub, '/research/compare'),
    ];
    return Scaffold(
      appBar: AppBar(title: Text(l.gResearchHub)),
      body: ListView(padding: const EdgeInsets.all(Tok.s16), children: [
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
        const GgmResearchLinks(),
        ResearchNote(l.gResearchOnly),
      ]),
    );
  }
}

Widget _scaffold(BuildContext context, String title, Widget body, {List<Widget>? actions}) =>
    Scaffold(appBar: AppBar(title: Text(title), actions: actions), body: body);

// ------------------------------------------------------------------ R6 integrity
class IntegrityScreen extends ConsumerWidget {
  const IntegrityScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return _scaffold(
      context,
      l.gIntegrity,
      AsyncBody<J>(
        value: ref.watch(integrityProvider),
        onRefresh: () => ref.refresh(integrityProvider.future),
        builder: (c, d) {
          final s = d.o('summary');
          final rows = d.l('strategies')..sort((a, b) => (b.d('sharpe_r4') ?? -99).compareTo(a.d('sharpe_r4') ?? -99));
          return [
            SectionCard(
              title: l.gPlainSummary,
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(l.gIntegrityLine(s.i('dsr_pass'), s.i('n', 42), s.i('net_positive_r4'), s.i('gross_positive'))),
                gap(),
                KVx(l.gLibraryPbo, fmtNum(d.o('library_pbo').d('pbo'), digits: 3), 'pbo'),
                KVx(l.gTrials, d.s('n_trials'), 'dsr'),
                KVx(l.gWf70, '${s.i('wf_70pct')} / ${s.i('n', 42)}', 'walkforward'),
              ]),
            ),
            gap(),
            for (final r in rows)
              Card(
                margin: const EdgeInsets.only(bottom: Tok.s8),
                child: ListTile(
                  title: Text(r.s('name'), maxLines: 2, overflow: TextOverflow.ellipsis),
                  subtitle: Text('${r.s('tf')} · ${l.gTrades} ${r.i('trades')} · Sharpe ${fmtNum(r.d('sharpe_r4'))} · DSR ${fmtNum(r.d('dsr'), digits: 3)}'
                      ' · ${l.gFeeDrag} ${r.d('fee_drag_share') == null ? '--' : fmtPct(r.d('fee_drag_share'), digits: 0)}'),
                  trailing: VerdictChip(r.s('verdict')),
                  onTap: () => context.push('/research/health/${r.s('strategy_id')}'),
                ),
              ),
            ResearchNote(l.gReportOnly),
          ];
        },
      ),
    );
  }
}

// ------------------------------------------------------------------ R7-R10 pre-registered S43 / S44
class PreregScreen extends ConsumerWidget {
  const PreregScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return _scaffold(
      context,
      l.gPrereg,
      AsyncBody<J>(
        value: ref.watch(preregProvider),
        onRefresh: () => ref.refresh(preregProvider.future),
        builder: (c, d) {
          final res = d.o('results');
          return [
            Text(l.gPreregIntro(d.s('prereg_commit'))),
            gap(),
            for (final sid in ['GP-S43', 'GP-S44'])
              if (res.has(sid)) ...[_PreregCard(sid: sid, r: res.o(sid)), gap()],
            ResearchNote(d.s('note')),
          ];
        },
      ),
    );
  }
}

class _PreregCard extends StatelessWidget {
  const _PreregCard({required this.sid, required this.r});
  final String sid;
  final J r;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final m = r.o('metrics'), b = r.o('btc');
    return SectionCard(
      title: sid == 'GP-S43' ? l.gS43 : l.gS44,
      trailing: VerdictChip(r.s('verdict')),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        TileGrid(children: [
          StatTile(label: 'Sharpe', value: fmtNum(m.d('sharpe')), icon: Icons.show_chart),
          StatTile(label: 'BTC Sharpe', value: fmtNum(b.d('sharpe')), icon: Icons.currency_bitcoin),
          StatTile(label: l.gMaxDd, value: fmtPct(m.d('maxdd')), icon: Icons.trending_down),
          StatTile(label: l.gTrades, value: '${m.i('trades')}', icon: Icons.swap_vert),
        ]),
        gap(),
        for (final cr in r.l('criteria'))
          ListTile(
            dense: true,
            contentPadding: EdgeInsets.zero,
            leading: Icon(cr.b('pass') ? Icons.check_circle : Icons.cancel, color: cr.b('pass') ? Tok.goodOf(context) : Tok.badOf(context)),
            title: Text(cr.s('name')),
            subtitle: Text(_val(cr['value'])),
          ),
        Row(children: [const Spacer(), ExplainButton('dsr'), ExplainButton('pbo'), ExplainButton('prereg')]),
        TextButton.icon(onPressed: () => context.push('/research/health/$sid'), icon: const Icon(Icons.open_in_new), label: Text(l.gOpenCard)),
      ]),
    );
  }

  static String _val(Object? v) {
    if (v is num) return v.toStringAsFixed(3);
    if (v is Map) return v.entries.map((e) => '${e.key} ${e.value is num ? (e.value as num).toStringAsFixed(3) : e.value}').join(', ');
    return '${v ?? '--'}';
  }
}

// ------------------------------------------------------------------ K9 health cards + K10 explorer
class HealthListScreen extends ConsumerStatefulWidget {
  const HealthListScreen({super.key});
  @override
  ConsumerState<HealthListScreen> createState() => _HealthListState();
}

class _HealthListState extends ConsumerState<HealthListScreen> {
  String filter = 'all';
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return _scaffold(
      context,
      l.gHealthCards,
      AsyncBody<J>(
        value: ref.watch(healthCardsProvider),
        onRefresh: () => ref.refresh(healthCardsProvider.future),
        builder: (c, d) {
          final items = d.l('items').where((x) => filter == 'all' || x.s('verdict').toUpperCase() == filter).toList();
          return [
            Wrap(spacing: Tok.s8, children: [
              for (final f in ['all', 'FAIL', 'INCONCLUSIVE', 'PASS'])
                ChoiceChip(label: Text(f == 'all' ? l.gAll : f), selected: filter == f, onSelected: (_) => setState(() => filter = f)),
            ]),
            gap(),
            for (final x in items)
              Card(
                margin: const EdgeInsets.only(bottom: Tok.s8),
                child: ListTile(
                  title: Text(x.s('name'), maxLines: 2, overflow: TextOverflow.ellipsis),
                  subtitle: Text(x.s('why'), maxLines: 2, overflow: TextOverflow.ellipsis),
                  trailing: VerdictChip(x.s('verdict')),
                  onTap: () => context.push('/research/health/${x.s('strategy_id')}'),
                ),
              ),
            if (items.isEmpty) Text(l.empty),
          ];
        },
      ),
    );
  }
}

class HealthCardScreen extends ConsumerWidget {
  const HealthCardScreen({super.key, required this.id});
  final String id;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return _scaffold(
      context,
      l.gHealthCard,
      AsyncBody<J>(
        value: ref.watch(healthCardProvider(id)),
        onRefresh: () async {
          ref.invalidate(explorerProvider(id));
          await ref.refresh(healthCardProvider(id).future).then((_) {});
        },
        builder: (c, d) {
          final i = d.o('integrity');
          final ex = ref.watch(explorerProvider(id)).valueOrNull?.data;
          final eq = ex?.l('equity_curve') ?? const <J>[];
          final pts = [for (final p in eq) if (DateTime.tryParse(p.s('day')) != null) Point(DateTime.parse(p.s('day')), p.d('equity') ?? 1)];
          return [
            SectionCard(
              title: d.s('name'),
              trailing: VerdictChip(d.s('verdict')),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(d.s('why')),
                gap(),
                KV(l.gTrades, d.s('trades', '--')),
                KVx('DSR', fmtNum(d.d('dsr'), digits: 3), 'dsr'),
                KVx(l.gFeeDrag, d.d('fee_drag_share') == null ? '--' : fmtPct(d.d('fee_drag_share'), digits: 0), 'feedrag'),
                if (i.m.isNotEmpty) ...[
                  KVx('Sharpe (R4)', fmtNum(i.d('sharpe_r4')), 'sharpe'),
                  KVx(l.gMaxDd, fmtPct(i.d('maxdd_r4')), 'drawdown'),
                  KVx(l.gWfPositive, fmtPct(i.d('wf_share_positive'), digits: 0), 'walkforward'),
                  KV(l.gGrossNet, '${fmtPct(i.d('gross_total'))} / ${fmtPct(i.d('net_total_r4'))}'),
                ],
                KV(l.gForwardTrades, d.s('forward_trades', '0')),
              ]),
            ),
            gap(),
            if (pts.length > 1)
              SectionCard(
                title: l.gEquityCurve,
                child: TimeChart(series: [ChartSeries(l.gEquityCurve, pts, Tok.brandOf(c), fill: true)], yFormat: (v) => v.toStringAsFixed(2), name: 'equity_$id'),
              ),
            gap(),
            if (ex != null && ex.raw('folds').isNotEmpty)
              SectionCard(
                title: l.gFolds,
                child: Wrap(spacing: 6, runSpacing: 6, children: [
                  for (final f in ex.raw('folds'))
                    Chip(
                        label: Text('${((f as num? ?? 0) * 100).toStringAsFixed(1)} %'),
                        backgroundColor: ((f ?? 0) > 0 ? Tok.goodOf(c) : Tok.badOf(c)).withValues(alpha: 0.15)),
                ]),
              ),
            gap(),
            if (ex != null && ex.l('trades').isNotEmpty)
              SectionCard(
                title: l.gLastTrades,
                child: Column(children: [
                  for (final t in ex.l('trades').reversed.take(15))
                    KV('${t.s('symbol')} ${t.s('side')}', '${(t.d('r') ?? 0) >= 0 ? '+' : ''}${fmtNum(t.d('r'))} R', color: Tok.signOf(c, t.d('r') ?? 0)),
                ]),
              ),
            if (ex != null && ex['frozen_settings'] != null)
              ExpansionTile(title: Text(l.gFrozenSettings), children: [
                Padding(padding: const EdgeInsets.all(Tok.s12), child: SelectableText('${ex['frozen_settings']}', style: const TextStyle(fontSize: 11))),
              ]),
            if (d.raw('ledger_ids').isNotEmpty) KV(l.gLedgerIds, d.raw('ledger_ids').join(', ')),
            ResearchNote(l.gReadOnly),
          ];
        },
      ),
    );
  }
}

// ------------------------------------------------------------------ K8 forward-test dashboard
class ForwardTestScreen extends ConsumerWidget {
  const ForwardTestScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return _scaffold(
      context,
      l.gForward,
      AsyncBody<J>(
        value: ref.watch(forwardTestProvider),
        onRefresh: () => ref.refresh(forwardTestProvider.future),
        builder: (c, d) {
          final left = d.i('days_remaining');
          final running = d.i('days_running');
          final total = running + (left > 0 ? left : 0);
          final pts = d.l('points');
          List<Point> ser(String k) => [for (final p in pts) if (DateTime.tryParse(p.s('day')) != null) Point(DateTime.parse(p.s('day')), p.d(k) ?? 0)];
          return [
            SectionCard(
              child: Row(children: [
                ProgressRing(value: total > 0 ? running / total : 0, center: l.gDaysLeft(left), label: l.gForward),
                const SizedBox(width: Tok.s16),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text('S-A-vt', style: Theme.of(c).textTheme.titleLarge),
                    Text(l.gDecision(d.s('decision_date'))),
                    Text(d.s('state'), style: TextStyle(color: Tok.mutedOf(c))),
                  ]),
                ),
                const ExplainButton('forwardtest'),
              ]),
            ),
            gap(),
            TileGrid(children: [
              StatTile(label: l.gReturn, value: d.has('return_pct') ? '${fmtNum(d.d('return_pct'))} %' : '--', icon: Icons.show_chart),
              StatTile(label: l.gBtcReturn, value: d.has('btc_return_pct') ? '${fmtNum(d.d('btc_return_pct'))} %' : '--', icon: Icons.currency_bitcoin),
              StatTile(label: l.gMaxDd, value: d.has('max_dd_pct') ? '${fmtNum(d.d('max_dd_pct'))} %' : '--', icon: Icons.trending_down),
              StatTile(label: l.gBtcMaxDd, value: d.has('btc_max_dd_pct') ? '${fmtNum(d.d('btc_max_dd_pct'))} %' : '--', icon: Icons.trending_down),
            ]),
            gap(),
            if (pts.length > 1)
              SectionCard(
                title: l.gVsBtc,
                child: TimeChart(series: [
                  ChartSeries('S-A-vt', ser('equity'), Tok.brandOf(c)),
                  ChartSeries('BTC', ser('btc_buy_hold'), Tok.warnOf(c)),
                ], yFormat: (v) => v.toStringAsFixed(0), name: 'forward'),
              )
            else
              Text(l.gForwardEarly),
            KV(l.gTrades, d.s('trades', '0')),
            KV(l.gRecords, d.s('records', '0')),
            ResearchNote(d.s('note')),
          ];
        },
      ),
    );
  }
}

// ------------------------------------------------------------------ K1 readiness
class ReadinessScreen extends ConsumerWidget {
  const ReadinessScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return _scaffold(
      context,
      l.gReadiness,
      AsyncBody<J>(
        value: ref.watch(readinessProvider),
        onRefresh: () => ref.refresh(readinessProvider.future),
        builder: (c, d) => [
          SectionCard(
            child: Row(children: [
              Expanded(child: Text(l.gReadyCount(d.i('ready'), d.i('total')), style: Theme.of(c).textTheme.titleMedium)),
              const ExplainButton('readiness'),
            ]),
          ),
          Text(d.s('note'), style: TextStyle(color: Tok.warnOf(c))),
          gap(),
          for (final it in d.l('items'))
            Card(
              margin: const EdgeInsets.only(bottom: Tok.s8),
              child: ExpansionTile(
                title: Text(it.s('name', it.s('strategy_id')), maxLines: 2, overflow: TextOverflow.ellipsis),
                subtitle: Text(it.raw('reasons').isEmpty ? '' : '${it.raw('reasons').length} ${l.gReasons}'),
                trailing: VerdictChip(it.s('status')),
                children: [
                  for (final ch in it.l('checks'))
                    ListTile(
                      dense: true,
                      leading: Icon(ch.b('pass') ? Icons.check : Icons.close, color: ch.b('pass') ? Tok.goodOf(c) : Tok.badOf(c)),
                      title: Text(ch.s('label')),
                      trailing: Text(ch.s('value', '--')),
                    ),
                ],
              ),
            ),
        ],
      ),
    );
  }
}

// ------------------------------------------------------------------ K2-K7 risk overview
class RiskScreen extends ConsumerWidget {
  const RiskScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final hi = hinglishOf(ref);
    return _scaffold(
      context,
      l.gRisk,
      AsyncBody<J>(
        value: ref.watch(breakersProvider),
        onRefresh: () async {
          for (final p in [decayProvider, regimeProvider, portfolioProvider, signalsProvider, dataQualityProvider]) {
            ref.invalidate(p);
          }
          await ref.refresh(breakersProvider.future).then((_) {});
        },
        builder: (c, d) {
          final rg = ref.watch(regimeProvider).valueOrNull?.data;
          final dc = ref.watch(decayProvider).valueOrNull?.data;
          final pf = ref.watch(portfolioProvider).valueOrNull?.data;
          final sg = ref.watch(signalsProvider).valueOrNull?.data;
          final dq = ref.watch(dataQualityProvider).valueOrNull?.data;
          final ms = d.o('main_shadow');
          return [
            if (rg != null)
              SectionCard(
                title: l.gWeather,
                trailing: const ExplainButton('regime'),
                child: Center(child: WeatherMeter(state: rg.s('state'), label: hi ? rg.s('label_hi') : rg.s('label_en'))),
              ),
            gap(),
            SectionCard(
              title: l.gBreakers,
              trailing: const ExplainButton('breaker'),
              child: Column(children: [
                if (d.b('emergency_stop')) Text(l.gEmergencyOn, style: TextStyle(color: Tok.badOf(c), fontWeight: FontWeight.w700)),
                for (final w in d.l('lab'))
                  KV(w.s('wallet_id'), w.has('error') ? '--' : '${l.gDd} ${fmtNum(w.d('drawdown_pct'))} % · x${fmtNum(w.d('size_multiplier'), digits: 2)}'
                      '${w.b('daily_stop') ? ' · ${l.gDailyStop}' : ''}'),
                const Divider(),
                KV('MAIN (${l.gShadow})', '${l.gDd} ${fmtNum(ms.d('drawdown_pct'))} %'),
                if (ms.raw('would_do').isNotEmpty) Text(l.gWouldDo(ms.raw('would_do').join(', ')), style: TextStyle(color: Tok.warnOf(c))),
              ]),
            ),
            gap(),
            if (dc != null)
              SectionCard(
                title: l.gDecay,
                trailing: const ExplainButton('cusum'),
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  if (dc.l('items').isEmpty) Text(l.gDecayNone),
                  for (final x in dc.l('items'))
                    KV(x.s('name', x.s('strategy_id')), '${x.b('alarm') ? l.gAlarm : 'OK'} · ${x.i('trades')} ${l.gTrades}',
                        color: x.b('alarm') ? Tok.badOf(c) : null),
                  Text(dc.s('rule'), style: TextStyle(fontSize: 11, color: Tok.mutedOf(c))),
                ]),
              ),
            gap(),
            if (pf != null && pf.b('available'))
              SectionCard(
                title: l.gPortfolio,
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(pf.s('mode'), style: TextStyle(color: Tok.mutedOf(c))),
                  KV(l.gAvgCorr, fmtNum(pf.d('average_correlation'), digits: 3)),
                  for (final w in pf.raw('warnings')) Text('• $w', style: TextStyle(color: Tok.warnOf(c))),
                  for (final w in pf.l('weights').take(8)) KV(w.s('name', w.s('strategy_id')), 'HRP ${fmtPct(w.d('hrp_weight'))}'),
                  Text(pf.s('note'), style: const TextStyle(fontSize: 12)),
                ]),
              ),
            gap(),
            if (sg != null)
              SectionCard(
                title: l.gSignals,
                child: Column(children: [
                  if (sg.l('items').isEmpty) Text(l.empty),
                  for (final s in sg.l('items').take(8))
                    KV('${s.s('day')} ${s.s('metric')} ${s.s('symbol')}', '${s.s('value', '--')} (${s.s('quality')})'),
                  Text(sg.s('note'), style: const TextStyle(fontSize: 12)),
                ]),
              ),
            gap(),
            if (dq != null)
              SectionCard(
                title: l.gDataQuality,
                child: Column(children: [
                  KV(l.gRetries, dq.s('retry_attempts', '0')),
                  for (final p in dq.o('last').l('problems')) Text('• ${p.s('text')}', style: TextStyle(color: Tok.badOf(c))),
                  if (dq.o('last').l('problems').isEmpty) Text(l.gDataOk),
                ]),
              ),
          ];
        },
      ),
    );
  }
}

// ------------------------------------------------------------------ R1 experiments ledger
class LedgerScreen extends ConsumerStatefulWidget {
  const LedgerScreen({super.key});
  @override
  ConsumerState<LedgerScreen> createState() => _LedgerState();
}

class _LedgerState extends ConsumerState<LedgerScreen> {
  String kind = '';
  int page = 1;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final key = (kind, page);
    return _scaffold(
      context,
      l.gLedger,
      AsyncBody<J>(
        value: ref.watch(experimentsProvider(key)),
        onRefresh: () => ref.refresh(experimentsProvider(key).future),
        builder: (c, d) => [
          Wrap(spacing: Tok.s8, children: [
            for (final k in ['', 'prereg_eval', 'prereg_neighbourhood', 'integrity_r6'])
              ChoiceChip(
                  label: Text(k.isEmpty ? l.gAll : k),
                  selected: kind == k,
                  onSelected: (_) => setState(() {
                        kind = k;
                        page = 1;
                      })),
          ]),
          gap(),
          for (final e in d.l('items'))
            Card(
              margin: const EdgeInsets.only(bottom: Tok.s8),
              child: ExpansionTile(
                title: Text(e.s('name'), maxLines: 2, overflow: TextOverflow.ellipsis),
                subtitle: Text('${e.s('kind')} · ${e.s('id')}'),
                trailing: VerdictChip(e.s('verdict', '-')),
                children: [
                  Padding(
                    padding: const EdgeInsets.all(Tok.s12),
                    child: Column(children: [
                      KV(l.gCommit, e.s('code_commit')),
                      KV(l.gConfigId, e.s('config_id')),
                      KV(l.gWindow, e.raw('data_window').join(' .. ')),
                      KV(l.gSeed, e.s('seed')),
                      KV(l.gSurvivorship, e.b('survivorship_risk') ? l.gYes : l.gNo),
                      SelectableText('${e['metrics']}', style: const TextStyle(fontSize: 11)),
                    ]),
                  ),
                ],
              ),
            ),
          Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
            TextButton(onPressed: page > 1 ? () => setState(() => page--) : null, child: Text(l.gPrev)),
            Text('${d.i('page', 1)} · ${d.i('total')}'),
            TextButton(onPressed: d.b('has_more') ? () => setState(() => page++) : null, child: Text(l.gNext)),
          ]),
          ExportButtons(what: 'experiments'),
        ],
      ),
    );
  }
}

// ------------------------------------------------------------------ U17 compare
class CompareScreen extends ConsumerStatefulWidget {
  const CompareScreen({super.key, this.a = 'LAB-1', this.b = 'LAB-2'});
  final String a, b;
  @override
  ConsumerState<CompareScreen> createState() => _CompareState();
}

class _CompareState extends ConsumerState<CompareScreen> {
  late String a = widget.a, b = widget.b;
  static const wallets = ['MAIN', 'LAB-1', 'LAB-2', 'LAB-3', 'LAB-4', 'LAB-5', 'GP-S43', 'GP-S44'];
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    Widget pick(String v, ValueChanged<String> on) => DropdownButton<String>(
          value: v,
          isExpanded: true,
          items: [for (final w in wallets) DropdownMenuItem(value: w, child: Text(w))],
          onChanged: (x) => x == null ? null : setState(() => on(x)),
        );
    return _scaffold(
      context,
      l.gCompare,
      AsyncBody<J>(
        value: ref.watch(compareProvider((a, b))),
        onRefresh: () => ref.refresh(compareProvider((a, b)).future),
        builder: (c, d) {
          final x = d.o('a'), y = d.o('b');
          final keys = {...x.m.keys, ...y.m.keys}.where((k) => !const {'id', 'kind'}.contains(k)).toList();
          return [
            Row(children: [Expanded(child: pick(a, (v) => a = v)), const SizedBox(width: Tok.s12), Expanded(child: pick(b, (v) => b = v))]),
            gap(),
            Table(
              columnWidths: const {0: FlexColumnWidth(4), 1: FlexColumnWidth(3), 2: FlexColumnWidth(3)},
              children: [
                TableRow(children: [const SizedBox(), Text(a, style: const TextStyle(fontWeight: FontWeight.w700)), Text(b, style: const TextStyle(fontWeight: FontWeight.w700))]),
                for (final k in keys)
                  TableRow(children: [
                    Padding(padding: const EdgeInsets.symmetric(vertical: 6), child: Text(k.replaceAll('_', ' '), style: TextStyle(color: Tok.mutedOf(c)))),
                    Padding(padding: const EdgeInsets.symmetric(vertical: 6), child: Text(_v(x[k]))),
                    Padding(padding: const EdgeInsets.symmetric(vertical: 6), child: Text(_v(y[k]))),
                  ]),
              ],
            ),
            ResearchNote(l.gResearchOnly),
          ];
        },
      ),
    );
  }

  static String _v(Object? v) => v is double ? v.toStringAsFixed(3) : '${v ?? '--'}';
}

// ------------------------------------------------------------------ K11 backup status
class BackupScreen extends ConsumerWidget {
  const BackupScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return _scaffold(
      context,
      l.gBackup,
      AsyncBody<J>(
        value: ref.watch(backupProvider),
        onRefresh: () => ref.refresh(backupProvider.future),
        builder: (c, d) {
          final b = d.o('last_backup'), dr = d.o('last_drill');
          return [
            SectionCard(
              title: l.gLastBackup,
              child: Column(children: [
                KV(l.gWhen, b.has('created_at') ? utcPkt(b.s('created_at')) : '--'),
                KV(l.gOk, b.has('ok') ? (b.b('ok') ? l.gYes : l.gNo) : '--'),
                KV(l.gSize, b.has('size_bytes') ? '${(b.i('size_bytes') / 1024).toStringAsFixed(0)} KB' : '--'),
              ]),
            ),
            gap(),
            SectionCard(
              title: l.gLastDrill,
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                KV(l.gWhen, dr.has('at') ? utcPkt(dr.s('at')) : l.gNotYet),
                KV(l.gOk, dr.has('ok') ? (dr.b('ok') ? l.gYes : l.gNo) : '--'),
                KV(l.gTables, dr.s('tables', '--')),
                for (final p in dr.raw('problems')) Text('• $p', style: TextStyle(color: Tok.badOf(c))),
              ]),
            ),
            gap(),
            Text(d.s('schedule')),
            gap(),
            Text(d.s('drill_method'), style: TextStyle(color: Tok.mutedOf(c), fontSize: 12)),
          ];
        },
      ),
    );
  }
}
