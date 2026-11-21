import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:intl/intl.dart';

import '../core/api.dart';
import '../core/errors.dart';
import '../core/theme.dart';
import '../l10n/app_localizations.dart';

// ------------------------------------------------------------------ formatting
/// Values that round to zero print as "$0.00" (never "-$0.00" from float noise).
String money(num? v, {int digits = 2}) =>
    v == null ? '--' : NumberFormat.currency(symbol: '\$', decimalDigits: digits).format(_zeroIfTiny(v, digits));
String pct(num? v, {int digits = 1}) => v == null ? '--' : '${_zeroIfTiny(v, digits).toStringAsFixed(digits)} %';
num _zeroIfTiny(num v, int digits) {
  var lim = 0.5;
  for (var i = 0; i < digits; i++) {
    lim /= 10;
  }
  return v.abs() < lim ? 0 : v;
}
String num2(num? v, {int digits = 2}) => v == null ? '--' : v.toStringAsFixed(digits);
String price(num? v) => v == null ? '--' : (v.abs() >= 100 ? v.toStringAsFixed(2) : v.toStringAsPrecision(5));

/// "2026-11-19T05:33:05+00:00" -> "19 Nov 05:33 UTC (10:33 PKT)". UTC stored, PKT only shown.
String utcPkt(String iso) {
  final t = DateTime.tryParse(iso)?.toUtc();
  if (t == null) return iso.isEmpty ? '--' : iso;
  final pkt = t.add(const Duration(hours: 5));
  return '${DateFormat('d MMM HH:mm').format(t)} UTC (${DateFormat('HH:mm').format(pkt)} PKT)';
}

String agoText(DateTime t) {
  final d = DateTime.now().toUtc().difference(t.toUtc());
  if (d.inMinutes < 1) return 'just now';
  if (d.inMinutes < 60) return '${d.inMinutes} min ago';
  if (d.inHours < 24) return '${d.inHours} h ago';
  return '${d.inDays} d ago';
}

void tapHaptic() => HapticFeedback.selectionClick();

// ------------------------------------------------------------------ building blocks
class SectionCard extends StatelessWidget {
  const SectionCard({super.key, this.title, this.trailing, required this.child, this.padding = const EdgeInsets.all(Tok.s16)});
  final String? title;
  final Widget? trailing;
  final Widget child;
  final EdgeInsets padding;
  @override
  Widget build(BuildContext context) => Card(
        child: Padding(
          padding: padding,
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            if (title != null)
              Padding(
                padding: const EdgeInsets.only(bottom: Tok.s12),
                child: Row(children: [
                  Expanded(child: Text(title!, style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w600))),
                  if (trailing != null) trailing!,
                ]),
              ),
            child,
          ]),
        ),
      );
}

class StatTile extends StatelessWidget {
  const StatTile({super.key, required this.label, required this.value, this.color, this.icon});
  final String label, value;
  final Color? color;
  final IconData? icon;
  @override
  Widget build(BuildContext context) => Semantics(
        label: '$label: $value',
        excludeSemantics: true,
        child: Container(
          padding: const EdgeInsets.all(Tok.s12),
          decoration: BoxDecoration(color: Tok.surfaceHighOf(context), borderRadius: BorderRadius.circular(Tok.radius)),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [
            Row(children: [
              if (icon != null) ...[Icon(icon, size: 16, color: Tok.mutedOf(context)), const SizedBox(width: 6)],
              Flexible(child: Text(label, maxLines: 2, overflow: TextOverflow.ellipsis, style: TextStyle(fontSize: 12, color: Tok.mutedOf(context)))),
            ]),
            const SizedBox(height: 6),
            Text(value, maxLines: 1, overflow: TextOverflow.ellipsis,
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700, color: color ?? Theme.of(context).colorScheme.onSurface)),
          ]),
        ),
      );
}

/// Two or more [StatTile]s per row that wrap on narrow phones (360 dp) and large font sizes.
class TileGrid extends StatelessWidget {
  const TileGrid({super.key, required this.children, this.minTile = 150});
  final List<Widget> children;
  final double minTile;
  @override
  Widget build(BuildContext context) => LayoutBuilder(builder: (c, box) {
        final cols = (box.maxWidth / minTile).floor().clamp(1, 4);
        final w = (box.maxWidth - (cols - 1) * Tok.s8) / cols;
        return Wrap(spacing: Tok.s8, runSpacing: Tok.s8, children: [for (final ch in children) SizedBox(width: w, child: ch)]);
      });
}

class KV extends StatelessWidget {
  const KV(this.k, this.v, {super.key, this.color});
  final String k, v;
  final Color? color;
  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.symmetric(vertical: 6),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Expanded(flex: 5, child: Text(k, style: TextStyle(color: Tok.mutedOf(context)))),
          const SizedBox(width: Tok.s8),
          Expanded(flex: 6, child: Text(v, textAlign: TextAlign.end, style: TextStyle(color: color, fontWeight: FontWeight.w600))),
        ]),
      );
}

class SourceText extends StatelessWidget {
  const SourceText(this.name, {super.key});
  final String name;
  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(top: Tok.s8),
        child: Text(L.of(context).source(name), style: TextStyle(fontSize: 11, color: Tok.mutedOf(context))),
      );
}

class VerdictChip extends StatelessWidget {
  const VerdictChip(this.verdict, {super.key});
  final String verdict;
  @override
  Widget build(BuildContext context) {
    final v = verdict.toUpperCase();
    final c = switch (v) {
      'PASS' || 'ROBUST' || 'ACTIVE' || 'OK' => Tok.goodOf(context),
      'FAIL' || 'FAILED' || 'NOT ROBUST' => Tok.badOf(context),
      _ => Tok.warnOf(context),
    };
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(color: c.withValues(alpha: 0.15), borderRadius: BorderRadius.circular(20)),
      child: Text(v, style: TextStyle(color: c, fontSize: 12, fontWeight: FontWeight.w700)),
    );
  }
}

// ------------------------------------------------------------------ async states: skeleton, error, empty, offline
class Skeleton extends StatefulWidget {
  const Skeleton({super.key, this.blocks = 4});
  final int blocks;
  @override
  State<Skeleton> createState() => _SkeletonState();
}

class _SkeletonState extends State<Skeleton> with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 1100))..repeat(reverse: true);
  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final base = Tok.surfaceHighOf(context);
    final reduce = MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    return Semantics(
      label: 'Loading',
      child: ListView(
        padding: const EdgeInsets.all(Tok.s16),
        physics: const NeverScrollableScrollPhysics(),
        children: [
          for (var i = 0; i < widget.blocks; i++)
            AnimatedBuilder(
              animation: _c,
              builder: (_, __) => Container(
                height: i == 0 ? 140 : 84,
                margin: const EdgeInsets.only(bottom: Tok.s12),
                decoration: BoxDecoration(
                    color: base.withValues(alpha: reduce ? 0.8 : 0.5 + 0.4 * _c.value), borderRadius: BorderRadius.circular(Tok.radius)),
              ),
            ),
        ],
      ),
    );
  }
}

class MessageView extends StatelessWidget {
  const MessageView({super.key, required this.icon, required this.text, this.onRetry});
  final IconData icon;
  final String text;
  final VoidCallback? onRetry;
  @override
  Widget build(BuildContext context) => ListView(
        padding: const EdgeInsets.all(Tok.s24),
        children: [
          const SizedBox(height: 60),
          Icon(icon, size: 48, color: Tok.mutedOf(context)),
          const SizedBox(height: Tok.s16),
          Text(text, textAlign: TextAlign.center, style: const TextStyle(fontSize: 16)),
          if (onRetry != null) ...[
            const SizedBox(height: Tok.s16),
            Center(child: FilledButton.icon(onPressed: onRetry, icon: const Icon(Icons.refresh), label: Text(L.of(context).retry))),
          ],
        ],
      );
}

class FreshnessBar extends StatelessWidget {
  const FreshnessBar(this.loaded, {super.key});
  final Loaded<Object?> loaded;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final warn = loaded.offline || loaded.stale;
    return Semantics(
      liveRegion: true,
      child: Container(
        width: double.infinity,
        margin: const EdgeInsets.only(bottom: Tok.s12),
        padding: const EdgeInsets.symmetric(horizontal: Tok.s12, vertical: 6),
        decoration: BoxDecoration(
            color: warn ? Tok.warnOf(context).withValues(alpha: 0.14) : Colors.transparent, borderRadius: BorderRadius.circular(10)),
        child: Row(children: [
          Icon(loaded.offline ? Icons.cloud_off : Icons.schedule, size: 14, color: warn ? Tok.warnOf(context) : Tok.mutedOf(context)),
          const SizedBox(width: 6),
          Expanded(
            child: Text(
              [if (loaded.offline) l.offlineBanner else if (loaded.stale) l.staleBanner, l.lastUpdated(agoText(loaded.fetchedAt))].join(' · '),
              style: TextStyle(fontSize: 12, color: warn ? Tok.warnOf(context) : Tok.mutedOf(context)),
            ),
          ),
        ]),
      ),
    );
  }
}

/// Standard screen body for an `AsyncValue<Loaded<T>>`: skeleton -> data (with freshness bar + pull-to-refresh) -> error with retry.
class AsyncBody<T> extends ConsumerWidget {
  const AsyncBody({super.key, required this.value, required this.onRefresh, required this.builder, this.isEmpty});
  final AsyncValue<Loaded<T>> value;
  final Future<void> Function() onRefresh;
  final List<Widget> Function(BuildContext, T) builder;
  final bool Function(T)? isEmpty;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return RefreshIndicator(
      onRefresh: () async {
        tapHaptic();
        await onRefresh();
      },
      child: value.when(
        skipLoadingOnRefresh: true,
        loading: () => const Skeleton(),
        error: (e, _) {
          final err = e is AppError ? e : const AppError(ErrorKind.unknown);
          // GGM W10: the free server sleeps; while it wakes (network / 5xx / warming) retry by itself with a visible countdown.
          if (err.retryable) return WakeRetryView(error: err, onRetry: onRefresh);
          return MessageView(icon: Icons.error_outline, text: err.message(l), onRetry: onRefresh);
        },
        data: (d) {
          WakeRetryView.tries = 0;
          if (isEmpty != null && isEmpty!(d.data)) {
            return MessageView(icon: Icons.inbox_outlined, text: l.empty, onRetry: onRefresh);
          }
          return ListView(
            padding: const EdgeInsets.fromLTRB(Tok.s16, Tok.s8, Tok.s16, Tok.s24),
            physics: const AlwaysScrollableScrollPhysics(),
            children: [FreshnessBar(d), ...builder(context, d.data)],
          );
        },
      ),
    );
  }
}

Widget gap([double h = Tok.s12]) => SizedBox(height: h);

/// GGM W10: friendly "server jaag raha hai" state. Counts down 15 s and retries by itself, up to [maxTries] times, then waits for a tap.
class WakeRetryView extends StatefulWidget {
  const WakeRetryView({super.key, required this.error, required this.onRetry, this.seconds = 15, this.maxTries = 6});
  final AppError error;
  final Future<void> Function() onRetry;
  final int seconds, maxTries;
  static int tries = 0;
  @override
  State<WakeRetryView> createState() => _WakeRetryViewState();
}

class _WakeRetryViewState extends State<WakeRetryView> {
  late int left = widget.seconds;
  bool _stopped = false;
  Timer? _t;

  @override
  void initState() {
    super.initState();
    _start();
  }

  @override
  void didUpdateWidget(WakeRetryView old) {
    super.didUpdateWidget(old);
    if (!identical(old.error, widget.error)) _start();          // the retry failed again: count down once more
  }

  void _start() {
    _t?.cancel();
    left = widget.seconds;
    WakeRetryView.tries++;
    _stopped = WakeRetryView.tries > widget.maxTries;
    if (_stopped) return;
    _t = Timer.periodic(const Duration(seconds: 1), (t) {
      if (!mounted) return t.cancel();
      if (left <= 1) {
        t.cancel();
        widget.onRetry();
        return;
      }
      setState(() => left--);
    });
  }

  @override
  void dispose() {
    _t?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return ListView(padding: const EdgeInsets.all(Tok.s24), children: [
      const SizedBox(height: 60),
      Icon(widget.error.kind == ErrorKind.network ? Icons.wifi_off : Icons.hourglass_top, size: 48, color: Tok.mutedOf(context)),
      const SizedBox(height: Tok.s16),
      Text(widget.error.message(l), textAlign: TextAlign.center, style: const TextStyle(fontSize: 16)),
      const SizedBox(height: Tok.s8),
      if (!_stopped)
        Semantics(
          liveRegion: true,
          child: Text(l.zWaking(left, WakeRetryView.tries.clamp(1, widget.maxTries)), textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context))),
        ),
      const SizedBox(height: Tok.s16),
      Center(
        child: FilledButton.icon(
          onPressed: () {
            WakeRetryView.tries = 0;
            widget.onRetry();
          },
          icon: const Icon(Icons.refresh),
          label: Text(l.retry),
        ),
      ),
    ]);
  }
}
