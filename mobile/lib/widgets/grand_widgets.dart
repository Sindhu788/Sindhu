import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../app/providers.dart';
import '../core/theme.dart';
import '../data/grand.dart';
import '../features/help/content.dart';
import '../l10n/app_localizations.dart';
import 'common.dart';

bool hinglishOf(WidgetRef ref) => ref.watch(prefsStateProvider).locale.countryCode == 'IN';

/// U4: small "?" button next to a metric. Opens a sheet with the plain meaning (English or Hinglish, following the app language).
class ExplainButton extends ConsumerWidget {
  const ExplainButton(this.termKey, {super.key});
  final String termKey;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    if (!flagOn(ref, 'u_explain')) return const SizedBox.shrink();
    final t = termFor(termKey);
    if (t == null) return const SizedBox.shrink();
    final hi = hinglishOf(ref);
    return IconButton(
      visualDensity: VisualDensity.compact,
      iconSize: 18,
      tooltip: L.of(context).gExplain,
      icon: Icon(Icons.help_outline, color: Tok.mutedOf(context)),
      onPressed: () {
        tapHaptic();
        showModalBottomSheet<void>(
          context: context,
          showDragHandle: true,
          builder: (c) => Padding(
            padding: const EdgeInsets.fromLTRB(Tok.s24, 0, Tok.s24, Tok.s24),
            child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(hi ? t.hi : t.en, style: Theme.of(c).textTheme.titleLarge),
              gap(),
              Text(hi ? t.textHi : t.textEn, style: const TextStyle(fontSize: 16, height: 1.4)),
              gap(),
              Text(hi ? t.textEn : t.textHi, style: TextStyle(color: Tok.mutedOf(c))),
            ]),
          ),
        );
      },
    );
  }
}

/// KV row with an explain button.
class KVx extends StatelessWidget {
  const KVx(this.k, this.v, this.term, {super.key, this.color});
  final String k, v, term;
  final Color? color;
  @override
  Widget build(BuildContext context) => Row(children: [
        Expanded(child: KV(k, v, color: color)),
        ExplainButton(term),
      ]);
}

Color lightColor(BuildContext c, String s) => switch (s) {
      'green' => Tok.goodOf(c),
      'red' => Tok.badOf(c),
      _ => Tok.warnOf(c),
    };

/// U2 traffic lights: one row per subsystem.
class TrafficLights extends StatelessWidget {
  const TrafficLights(this.lights, {super.key});
  final List<J> lights;
  @override
  Widget build(BuildContext context) => Column(children: [
        for (final x in lights)
          Semantics(
            label: '${x.s('label')}: ${x.s('color')}, ${x.s('text')}',
            excludeSemantics: true,
            child: Padding(
              padding: const EdgeInsets.symmetric(vertical: 5),
              child: Row(children: [
                Container(width: 12, height: 12, decoration: BoxDecoration(color: lightColor(context, x.s('color')), shape: BoxShape.circle)),
                const SizedBox(width: Tok.s12),
                Expanded(flex: 4, child: Text(x.s('label'))),
                Expanded(flex: 5, child: Text(x.s('text'), textAlign: TextAlign.end, maxLines: 2, overflow: TextOverflow.ellipsis,
                    style: TextStyle(color: Tok.mutedOf(context), fontSize: 12))),
              ]),
            ),
          ),
      ]);
}

/// U22 / D2: animated semicircle meter (market weather). Respects reduced motion.
class WeatherMeter extends StatelessWidget {
  const WeatherMeter({super.key, required this.state, required this.label});
  final String state, label;
  static double posOf(String s) => switch (s) { 'trend_down' => 0.15, 'range' => 0.5, 'trend_up' => 0.85, 'high_vol' => 0.97, _ => 0.5 };
  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    final target = posOf(state);
    return Semantics(
      label: label,
      excludeSemantics: true,
      child: TweenAnimationBuilder<double>(
        tween: Tween(begin: reduce ? target : 0.5, end: target),
        duration: reduce ? Duration.zero : const Duration(milliseconds: 900),
        curve: Curves.easeOutBack,
        builder: (c, v, _) => Column(children: [
          SizedBox(height: 90, width: 180, child: CustomPaint(painter: _MeterPainter(v, Tok.badOf(c), Tok.warnOf(c), Tok.goodOf(c), Theme.of(c).colorScheme.onSurface))),
          Text(label, style: Theme.of(c).textTheme.titleMedium),
        ]),
      ),
    );
  }
}

class _MeterPainter extends CustomPainter {
  _MeterPainter(this.v, this.bad, this.warn, this.good, this.needle);
  final double v;
  final Color bad, warn, good, needle;
  @override
  void paint(Canvas canvas, Size size) {
    final c = Offset(size.width / 2, size.height);
    final r = math.min(size.width / 2, size.height) - 8;
    final p = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 12
      ..strokeCap = StrokeCap.round;
    final rect = Rect.fromCircle(center: c, radius: r);
    final cols = [bad, warn, good, bad];
    for (var i = 0; i < 4; i++) {
      p.color = cols[i].withValues(alpha: 0.8);
      canvas.drawArc(rect, math.pi + i * math.pi / 4 + 0.03, math.pi / 4 - 0.06, false, p);
    }
    final a = math.pi + v.clamp(0.0, 1.0) * math.pi;
    final n = Paint()
      ..color = needle
      ..strokeWidth = 3
      ..strokeCap = StrokeCap.round;
    canvas.drawLine(c, c + Offset(math.cos(a), math.sin(a)) * (r - 14), n);
    canvas.drawCircle(c, 5, Paint()..color = needle);
  }

  @override
  bool shouldRepaint(_MeterPainter o) => o.v != v;
}

/// D2: animated progress ring (e.g. forward-test days done / total).
class ProgressRing extends StatelessWidget {
  const ProgressRing({super.key, required this.value, required this.center, this.size = 96, this.label = ''});
  final double value;
  final String center, label;
  final double size;
  @override
  Widget build(BuildContext context) {
    final reduce = MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    return Semantics(
      label: label.isEmpty ? center : '$label: $center',
      excludeSemantics: true,
      child: TweenAnimationBuilder<double>(
        tween: Tween(begin: reduce ? value : 0, end: value.clamp(0.0, 1.0)),
        duration: reduce ? Duration.zero : const Duration(milliseconds: 1100),
        curve: Curves.easeOutCubic,
        builder: (c, v, _) => SizedBox(
          width: size,
          height: size,
          child: Stack(alignment: Alignment.center, children: [
            SizedBox(width: size, height: size, child: CircularProgressIndicator(value: v, strokeWidth: 8, backgroundColor: Tok.surfaceHighOf(c))),
            Text(center, textAlign: TextAlign.center, style: const TextStyle(fontWeight: FontWeight.w700)),
          ]),
        ),
      ),
    );
  }
}

/// Small "paper only / research only" footer used on every Grand screen.
class ResearchNote extends StatelessWidget {
  const ResearchNote(this.text, {super.key});
  final String text;
  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(top: Tok.s12),
        child: Text(text, textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context), fontSize: 12)),
      );
}

String fmtPct(double? v, {int digits = 1}) => v == null ? '--' : '${(v * 100).toStringAsFixed(digits)} %';
String fmtNum(double? v, {int digits = 2}) => v == null ? '--' : v.toStringAsFixed(digits);
