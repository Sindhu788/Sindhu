import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../core/theme.dart';

/// The SINDHU "mind": the S-shaped constellation from the app icon, gently breathing. Battery-friendly:
/// one AnimationController at a slow 6 s cycle; Flutter pauses it automatically when the tab is off-screen (TickerMode)
/// or the app is in the background, and it stands still when the phone asks for reduced motion. The glow colour follows
/// the system mood (green / amber / red).
class BrainPanel extends StatefulWidget {
  const BrainPanel({super.key, required this.mood, this.size = 150, required this.semantics});
  final String mood;
  final double size;
  final String semantics;
  @override
  State<BrainPanel> createState() => _BrainPanelState();
}

class _BrainPanelState extends State<BrainPanel> with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(vsync: this, duration: const Duration(seconds: 6));

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final reduce = MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    if (reduce) {
      _c.stop();
      _c.value = 0.5;
    } else if (!_c.isAnimating) {
      _c.repeat();
    }
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final glow = switch (widget.mood) {
      'green' || 'calm' => Tok.goodOf(context),
      'red' => Tok.badOf(context),
      _ => Tok.warnOf(context),
    };
    return Semantics(
      label: widget.semantics,
      image: true,
      child: RepaintBoundary(
        child: SizedBox(
          width: widget.size,
          height: widget.size,
          child: AnimatedBuilder(
            animation: _c,
            builder: (_, __) => CustomPaint(painter: BrainPainter(_c.value, Theme.of(context).colorScheme.primary, Tok.pink, glow)),
          ),
        ),
      ),
    );
  }
}

class BrainPainter extends CustomPainter {
  BrainPainter(this.t, this.line, this.accent, this.glow);
  final double t;
  final Color line, accent, glow;

  static List<Offset> points(Size s) {
    final cx = s.width / 2, cy = s.height / 2, rr = s.width * 0.18;
    final pts = <Offset>[];
    for (var i = 0; i < 8; i++) {
      final a = (35 + i * 235 / 7) * math.pi / 180;
      pts.add(Offset(cx + rr * math.cos(a), cy - rr - rr * math.sin(a)));
    }
    for (var i = 1; i < 8; i++) {
      final a = (90 - i * 235 / 7) * math.pi / 180;
      pts.add(Offset(cx + rr * math.cos(a), cy + rr - rr * math.sin(a)));
    }
    return pts;
  }

  @override
  void paint(Canvas canvas, Size size) {
    final pts = points(size);
    final phase = t * 2 * math.pi;
    final halo = Paint()
      ..shader = RadialGradient(colors: [glow.withValues(alpha: 0.28 + 0.08 * math.sin(phase)), glow.withValues(alpha: 0)])
          .createShader(Rect.fromCircle(center: size.center(Offset.zero), radius: size.width / 2));
    canvas.drawCircle(size.center(Offset.zero), size.width / 2, halo);
    final lp = Paint()
      ..color = line.withValues(alpha: 0.85)
      ..strokeWidth = 2
      ..strokeCap = StrokeCap.round;
    for (var i = 0; i < pts.length - 1; i++) {
      canvas.drawLine(pts[i], pts[i + 1], lp);
    }
    final thin = Paint()
      ..color = line.withValues(alpha: 0.35)
      ..strokeWidth = 1;
    for (var i = 0; i < pts.length - 2; i += 3) {
      canvas.drawLine(pts[i], pts[i + 2], thin);
    }
    // a travelling "thought" pulse along the S
    final k = (t * (pts.length - 1)).floor().clamp(0, pts.length - 2);
    final f = t * (pts.length - 1) - k;
    final pulse = Offset.lerp(pts[k], pts[k + 1], f)!;
    canvas.drawCircle(pulse, size.width * 0.035, Paint()..color = accent.withValues(alpha: 0.9));
    for (var i = 0; i < pts.length; i++) {
      final tw = 0.75 + 0.25 * math.sin(phase + i * 0.9);
      final r = size.width * (i % 3 == 0 ? 0.03 : 0.021) * tw;
      canvas.drawCircle(pts[i], r * 2.2, Paint()..color = (i % 4 == 0 ? accent : Colors.white).withValues(alpha: 0.15 * tw));
      canvas.drawCircle(pts[i], r, Paint()..color = i % 4 == 0 ? accent : Colors.white);
    }
  }

  @override
  bool shouldRepaint(BrainPainter old) => old.t != t || old.glow != glow || old.line != line;
}
