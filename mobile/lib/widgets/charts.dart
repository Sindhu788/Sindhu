import 'dart:math' as math;

import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

import '../core/theme.dart';
import '../data/models.dart';
import '../l10n/app_localizations.dart';
import 'common.dart';

class ChartSeries {
  const ChartSeries(this.label, this.points, this.color, {this.fill = false});
  final String label;
  final List<Point> points;
  final Color color;
  final bool fill;
}

enum ChartRange { d7, m1, m3, all }

/// Pure helper (unit-tested): keep only points inside the chosen range, measured back from the last point.
List<Point> clipRange(List<Point> pts, ChartRange r) {
  if (pts.isEmpty || r == ChartRange.all) return pts;
  final days = switch (r) { ChartRange.d7 => 7, ChartRange.m1 => 30, ChartRange.m3 => 90, ChartRange.all => 0 };
  final from = pts.last.t.subtract(Duration(days: days));
  return pts.where((p) => !p.t.isBefore(from)).toList();
}

/// Line / area chart over time: range chips, pinch-zoom + pan (horizontal), touch crosshair + tooltip, TalkBack summary.
/// The plotted values are exactly the API values (no smoothing, no resampling).
class TimeChart extends StatefulWidget {
  const TimeChart({super.key, required this.series, required this.yFormat, this.height = 220, this.showRange = true, this.name = 'chart'});
  final List<ChartSeries> series;
  final String Function(double) yFormat;
  final double height;
  final bool showRange;
  final String name;
  @override
  State<TimeChart> createState() => _TimeChartState();
}

class _TimeChartState extends State<TimeChart> {
  ChartRange range = ChartRange.all;

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final muted = Tok.mutedOf(context);
    final clipped = [for (final s in widget.series) ChartSeries(s.label, clipRange(s.points, range), s.color, fill: s.fill)];
    final all = [for (final s in clipped) ...s.points];
    if (all.isEmpty) return SizedBox(height: 80, child: Center(child: Text(l.empty, style: TextStyle(color: muted))));
    final t0 = all.map((p) => p.t.millisecondsSinceEpoch).reduce(math.min).toDouble();
    final t1 = all.map((p) => p.t.millisecondsSinceEpoch).reduce(math.max).toDouble();
    var lo = all.map((p) => p.v).reduce(math.min), hi = all.map((p) => p.v).reduce(math.max);
    if (hi - lo < 1e-9) {
      lo -= 1;
      hi += 1;
    }
    final pad = (hi - lo) * 0.08;
    final first = clipped.first.points;
    final summary = first.isEmpty
        ? ''
        : l.chartSummary(clipped.first.label, first.length, widget.yFormat(first.last.v), widget.yFormat(first.map((p) => p.v).reduce(math.min)),
            widget.yFormat(first.map((p) => p.v).reduce(math.max)));
    return Semantics(
      label: summary,
      excludeSemantics: true,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        if (widget.showRange)
          Wrap(spacing: 6, children: [
            for (final r in ChartRange.values)
              ChoiceChip(
                label: Text(switch (r) { ChartRange.d7 => l.chartRange7d, ChartRange.m1 => l.chartRange1m, ChartRange.m3 => l.chartRange3m, ChartRange.all => l.chartRangeAll }),
                selected: range == r,
                onSelected: (_) {
                  tapHaptic();
                  setState(() => range = r);
                },
                visualDensity: VisualDensity.compact,
              ),
          ]),
        const SizedBox(height: Tok.s8),
        SizedBox(
          height: widget.height,
          child: LineChart(
            LineChartData(
              minX: t0,
              maxX: t1 == t0 ? t0 + 86400000 : t1,
              minY: lo - pad,
              maxY: hi + pad,
              clipData: const FlClipData.all(),
              gridData: FlGridData(
                drawVerticalLine: false,
                getDrawingHorizontalLine: (_) => FlLine(color: muted.withValues(alpha: 0.15), strokeWidth: 1),
              ),
              borderData: FlBorderData(show: false),
              titlesData: FlTitlesData(
                topTitles: const AxisTitles(),
                rightTitles: const AxisTitles(),
                leftTitles: AxisTitles(
                  sideTitles: SideTitles(
                    showTitles: true,
                    reservedSize: 54,
                    getTitlesWidget: (v, m) => v == m.max || v == m.min
                        ? const SizedBox.shrink()
                        : Text(widget.yFormat(v), style: TextStyle(fontSize: 10, color: muted)),
                  ),
                ),
                bottomTitles: AxisTitles(
                  sideTitles: SideTitles(
                    showTitles: true,
                    reservedSize: 22,
                    interval: math.max(86400000.0, (t1 - t0) / 3),
                    getTitlesWidget: (v, m) => v == m.max || v == m.min
                        ? const SizedBox.shrink()
                        : Text(DateFormat('d MMM').format(DateTime.fromMillisecondsSinceEpoch(v.toInt(), isUtc: true)),
                            style: TextStyle(fontSize: 10, color: muted)),
                  ),
                ),
              ),
              lineTouchData: LineTouchData(
                handleBuiltInTouches: true,
                getTouchedSpotIndicator: (bar, idx) => [
                  for (final _ in idx)
                    TouchedSpotIndicatorData(FlLine(color: muted.withValues(alpha: 0.6), strokeWidth: 1, dashArray: [4, 4]),
                        FlDotData(getDotPainter: (s, p, b, i) => FlDotCirclePainter(radius: 4, color: b.color ?? Colors.white))),
                ],
                touchTooltipData: LineTouchTooltipData(
                  getTooltipColor: (_) => Tok.surfaceHighOf(context),
                  getTooltipItems: (spots) => [
                    for (final s in spots)
                      LineTooltipItem(
                        '${clipped[s.barIndex].label}: ${widget.yFormat(s.y)}${s.barIndex == 0 ? '\n${DateFormat('d MMM yyyy').format(DateTime.fromMillisecondsSinceEpoch(s.x.toInt(), isUtc: true))}' : ''}',
                        TextStyle(color: clipped[s.barIndex].color, fontSize: 12, fontWeight: FontWeight.w600),
                      ),
                  ],
                ),
              ),
              lineBarsData: [
                for (final s in clipped)
                  LineChartBarData(
                    spots: [for (final p in s.points) FlSpot(p.t.millisecondsSinceEpoch.toDouble(), p.v)],
                    color: s.color,
                    barWidth: 2,
                    isCurved: false,
                    dotData: FlDotData(show: s.points.length < 3),
                    belowBarData: BarAreaData(show: s.fill, color: s.color.withValues(alpha: 0.12)),
                  ),
              ],
            ),
            transformationConfig: const FlTransformationConfig(scaleAxis: FlScaleAxis.horizontal, minScale: 1, maxScale: 8),
            duration: const Duration(milliseconds: 250),
          ),
        ),
        Wrap(spacing: Tok.s12, children: [
          for (final s in clipped)
            Row(mainAxisSize: MainAxisSize.min, children: [
              Container(width: 10, height: 10, decoration: BoxDecoration(color: s.color, shape: BoxShape.circle)),
              const SizedBox(width: 4),
              Text(s.label, style: const TextStyle(fontSize: 12)),
            ]),
        ]),
      ]),
    );
  }
}

/// Horizontal-friendly bar chart of verdict counts (PASS / FAIL / INCONCLUSIVE ...).
class CountBars extends StatelessWidget {
  const CountBars({super.key, required this.counts, this.height = 160});
  final Map<String, int> counts;
  final double height;
  @override
  Widget build(BuildContext context) {
    final keys = counts.keys.toList()..sort();
    final muted = Tok.mutedOf(context);
    final maxV = counts.values.fold<int>(1, math.max).toDouble();
    Color colorOf(String k) => switch (k.toUpperCase()) {
          'PASS' => Tok.goodOf(context),
          'FAIL' => Tok.badOf(context),
          _ => Tok.warnOf(context),
        };
    return Semantics(
      label: keys.map((k) => '$k ${counts[k]}').join(', '),
      excludeSemantics: true,
      child: SizedBox(
        height: height,
        child: BarChart(BarChartData(
          maxY: maxV * 1.15,
          gridData: const FlGridData(show: false),
          borderData: FlBorderData(show: false),
          barTouchData: BarTouchData(
            touchTooltipData: BarTouchTooltipData(
              getTooltipColor: (_) => Tok.surfaceHighOf(context),
              getTooltipItem: (g, gi, rod, ri) => BarTooltipItem('${keys[g.x]}: ${rod.toY.toInt()}', TextStyle(color: rod.color, fontWeight: FontWeight.w700)),
            ),
          ),
          titlesData: FlTitlesData(
            topTitles: const AxisTitles(),
            rightTitles: const AxisTitles(),
            leftTitles: const AxisTitles(),
            bottomTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                reservedSize: 26,
                getTitlesWidget: (v, m) => Padding(
                  padding: const EdgeInsets.only(top: 6),
                  child: Text('${keys[v.toInt()]} ${counts[keys[v.toInt()]]}', style: TextStyle(fontSize: 11, color: muted)),
                ),
              ),
            ),
          ),
          barGroups: [
            for (var i = 0; i < keys.length; i++)
              BarChartGroupData(x: i, barRods: [
                BarChartRodData(toY: counts[keys[i]]!.toDouble(), color: colorOf(keys[i]), width: 26, borderRadius: BorderRadius.circular(6)),
              ]),
          ],
        )),
      ),
    );
  }
}

/// Candlestick view of closed candles (price data only), pinch-zoom + pan, touch tooltip.
class CandleView extends StatelessWidget {
  const CandleView({super.key, required this.candles, this.height = 240});
  final List<Candle> candles;
  final double height;
  @override
  Widget build(BuildContext context) {
    if (candles.isEmpty) return const SizedBox.shrink();
    final muted = Tok.mutedOf(context);
    final lo = candles.map((c) => c.l).reduce(math.min), hi = candles.map((c) => c.h).reduce(math.max);
    final pad = (hi - lo) * 0.05;
    final up = Tok.goodOf(context), down = Tok.badOf(context);
    final last = candles.last;
    return Semantics(
      label: '${candles.length} candles, last close ${price(last.c)}, low ${price(lo)}, high ${price(hi)}',
      excludeSemantics: true,
      child: SizedBox(
        height: height,
        child: CandlestickChart(
          CandlestickChartData(
            candlestickSpots: [
              for (var i = 0; i < candles.length; i++)
                CandlestickSpot(x: i.toDouble(), open: candles[i].o, high: candles[i].h, low: candles[i].l, close: candles[i].c),
            ],
            minX: -1,
            maxX: candles.length.toDouble(),
            minY: lo - pad,
            maxY: hi + pad,
            clipData: const FlClipData.all(),
            borderData: FlBorderData(show: false),
            gridData: FlGridData(drawVerticalLine: false, getDrawingHorizontalLine: (_) => FlLine(color: muted.withValues(alpha: 0.15), strokeWidth: 1)),
            candlestickPainter: DefaultCandlestickPainter(
              candlestickStyleProvider: (spot, index) {
                final c = spot.close >= spot.open ? up : down;
                return CandlestickStyle(lineColor: c, lineWidth: 1, bodyStrokeColor: c, bodyStrokeWidth: 0, bodyFillColor: c, bodyWidth: 4, bodyRadius: 1);
              },
            ),
            titlesData: FlTitlesData(
              topTitles: const AxisTitles(),
              rightTitles: const AxisTitles(),
              bottomTitles: const AxisTitles(),
              leftTitles: AxisTitles(
                sideTitles: SideTitles(
                  showTitles: true,
                  reservedSize: 54,
                  getTitlesWidget: (v, m) => v == m.max || v == m.min ? const SizedBox.shrink() : Text(price(v), style: TextStyle(fontSize: 10, color: muted)),
                ),
              ),
            ),
            candlestickTouchData: CandlestickTouchData(
              touchTooltipData: CandlestickTouchTooltipData(
                getTooltipColor: (_) => Tok.surfaceHighOf(context),
                getTooltipItems: (painter, spot, i) {
                  final c = candles[i];
                  return CandlestickTooltipItem(
                      '${DateFormat('d MMM').format(c.t)}\nO ${price(c.o)}  H ${price(c.h)}\nL ${price(c.l)}  C ${price(c.c)}',
                      textStyle: TextStyle(fontSize: 11, color: Theme.of(context).colorScheme.onSurface));
                },
              ),
            ),
          ),
          transformationConfig: const FlTransformationConfig(scaleAxis: FlScaleAxis.horizontal, minScale: 1, maxScale: 6),
        ),
      ),
    );
  }
}
