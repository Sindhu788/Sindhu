import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/theme.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/charts.dart';
import '../../widgets/common.dart';

class SchoolScreen extends ConsumerWidget {
  const SchoolScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.schoolTitle)),
      body: AsyncBody<SchoolData>(
        value: ref.watch(schoolProvider),
        onRefresh: () => ref.refresh(schoolProvider.future),
        isEmpty: (s) => s.units.isEmpty,
        builder: (context, s) {
          final counts = <String, int>{};
          for (final u in s.units) {
            counts[u.verdict] = (counts[u.verdict] ?? 0) + 1;
          }
          return [
            if (s.todayConcept.isNotEmpty)
              SectionCard(
                title: '${l.schoolToday}: ${s.todayConcept.toUpperCase()}',
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(s.todayWhat), gap(Tok.s8), Text(s.todayHow, style: TextStyle(color: Tok.mutedOf(context)))]),
              ),
            gap(),
            SectionCard(title: l.resultsVerdicts, child: CountBars(counts: counts, height: 140)),
            gap(),
            Text(l.schoolUnits, style: Theme.of(context).textTheme.titleMedium),
            gap(Tok.s8),
            for (var i = 0; i < s.units.length; i++)
              Card(
                margin: const EdgeInsets.only(bottom: Tok.s8),
                child: ListTile(
                  title: Text('${s.units[i].concept} · ${s.units[i].tf}', style: const TextStyle(fontWeight: FontWeight.w600)),
                  subtitle: Text('${s.units[i].trades} ${l.schoolTrades} · PF ${num2(s.units[i].pf)} · ${s.units[i].statusHelp}'),
                  trailing: VerdictChip(s.units[i].verdict),
                  onTap: () => context.push('/more/school/$i'),
                ),
              ),
            const SourceText('/api/mobile/v1/school (School report cards)'),
          ];
        },
      ),
    );
  }
}

class SchoolUnitScreen extends ConsumerStatefulWidget {
  const SchoolUnitScreen({super.key, required this.index});
  final int index;
  @override
  ConsumerState<SchoolUnitScreen> createState() => _SchoolUnitState();
}

class _SchoolUnitState extends ConsumerState<SchoolUnitScreen> {
  String symbol = 'BTCUSDT';

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final school = ref.watch(schoolProvider);
    final unit = school.valueOrNull?.data.units.elementAtOrNull(widget.index);
    final tf = unit?.tf == '1d' ? '1d' : '4h';
    return Scaffold(
      appBar: AppBar(title: Text(unit == null ? l.schoolTitle : '${unit.concept} · ${unit.tf}')),
      body: AsyncBody<List<Candle>>(
        value: ref.watch(candlesProvider((symbol, tf))),
        onRefresh: () => ref.refresh(candlesProvider((symbol, tf)).future),
        builder: (context, candles) => [
          if (unit != null) ...[
            SectionCard(
              title: unit.unit,
              trailing: VerdictChip(unit.verdict),
              child: Column(children: [
                TileGrid(children: [
                  StatTile(label: l.schoolTrades, value: '${unit.trades}'),
                  StatTile(label: l.schoolWin, value: pct(unit.winPct)),
                  StatTile(label: l.schoolPf, value: num2(unit.pf, digits: 3)),
                  StatTile(label: l.schoolExp, value: num2(unit.expectancy, digits: 3), color: Tok.signOf(context, unit.expectancy)),
                  StatTile(label: l.schoolRandom, value: pct(unit.randomPercentile)),
                ]),
                if (unit.why.isNotEmpty) Padding(padding: const EdgeInsets.only(top: Tok.s12), child: Text(unit.why)),
              ]),
            ),
            gap(),
          ],
          SectionCard(
            title: '${l.schoolPrice} · $tf',
            trailing: SegmentedButton<String>(
              segments: const [ButtonSegment(value: 'BTCUSDT', label: Text('BTC')), ButtonSegment(value: 'ETHUSDT', label: Text('ETH'))],
              selected: {symbol},
              showSelectedIcon: false,
              onSelectionChanged: (s) => setState(() => symbol = s.first),
            ),
            child: CandleView(candles: candles),
          ),
          const SourceText('Binance spot, closed candles (/api/mobile/v1/candles)'),
        ],
      ),
    );
  }
}
