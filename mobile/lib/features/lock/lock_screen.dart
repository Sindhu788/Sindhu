import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/app_lock.dart';
import '../../core/theme.dart';
import '../../l10n/app_localizations.dart';

/// Wraps the WHOLE app (MaterialApp.router builder). While locked, the lock screen covers the router: the app underneath is
/// hidden from the screen, from touch and from TalkBack, so back navigation or a deep link cannot reveal anything.
class LockGate extends ConsumerStatefulWidget {
  const LockGate({super.key, required this.child});
  final Widget child;
  @override
  ConsumerState<LockGate> createState() => _LockGateState();
}

class _LockGateState extends ConsumerState<LockGate> with WidgetsBindingObserver {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState s) {
    final c = ref.read(lockProvider.notifier);
    if (s == AppLifecycleState.paused || s == AppLifecycleState.hidden) c.onBackground();
    if (s == AppLifecycleState.resumed) c.onForeground();
  }

  @override
  Widget build(BuildContext context) {
    final st = ref.watch(lockProvider);
    final cover = !st.ready || !st.hasPin || st.locked;
    return Stack(children: [
      ExcludeSemantics(excluding: cover, child: IgnorePointer(ignoring: cover, child: TickerMode(enabled: !cover, child: widget.child))),
      if (cover) const Positioned.fill(child: PopScope(canPop: false, child: _LockLayer())),
    ]);
  }
}

/// The lock layer sits above the router's Navigator, so it brings its own Overlay (tooltips, ink), created fresh each time it shows.
class _LockLayer extends StatefulWidget {
  const _LockLayer();
  @override
  State<_LockLayer> createState() => _LockLayerState();
}

class _LockLayerState extends State<_LockLayer> {
  late final OverlayEntry _entry = OverlayEntry(builder: (_) => const _Cover(), maintainState: true);

  @override
  Widget build(BuildContext context) => Overlay(initialEntries: [_entry]);
}

class _Cover extends ConsumerWidget {
  const _Cover();
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final st = ref.watch(lockProvider);
    // Still reading the phone's secure storage: the app stays covered, with the logo so a slow phone does not look frozen on an empty page.
    if (!st.ready) {
      return ColoredBox(
          color: Theme.of(context).scaffoldBackgroundColor,
          child: Center(child: Image.asset('assets/brand/splash.png', width: 150, height: 150, semanticLabel: 'SINDHU')));
    }
    return st.hasPin ? const LockScreen() : const SetPinScreen();
  }
}

/// Six dots + a number pad (no system keyboard, so no keyboard app can see the PIN).
class PinPad extends StatelessWidget {
  const PinPad({super.key, required this.length, required this.onDigit, required this.onBackspace, this.enabled = true, this.extra});
  final int length;
  final void Function(String) onDigit;
  final VoidCallback onBackspace;
  final bool enabled;
  final Widget? extra;

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final primary = Theme.of(context).colorScheme.primary;
    Widget key(String d) => SizedBox(
          width: 72,
          height: 64,
          child: TextButton(
            onPressed: enabled ? () => onDigit(d) : null,
            child: Text(d, style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w600)),
          ),
        );
    return Column(mainAxisSize: MainAxisSize.min, children: [
      Semantics(
        label: l.lockDigits(length, pinLength),
        child: Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          for (var i = 0; i < pinLength; i++)
            Container(
              margin: const EdgeInsets.all(7),
              width: 14,
              height: 14,
              decoration: BoxDecoration(shape: BoxShape.circle, color: i < length ? primary : Colors.transparent, border: Border.all(color: primary, width: 2)),
            ),
        ]),
      ),
      const SizedBox(height: Tok.s16),
      for (final row in const [['1', '2', '3'], ['4', '5', '6'], ['7', '8', '9']])
        Row(mainAxisAlignment: MainAxisAlignment.center, children: [for (final d in row) key(d)]),
      Row(mainAxisAlignment: MainAxisAlignment.center, children: [
        SizedBox(width: 72, height: 64, child: Center(child: extra ?? const SizedBox())),
        key('0'),
        SizedBox(
          width: 72,
          height: 64,
          child: IconButton(onPressed: enabled ? onBackspace : null, icon: const Icon(Icons.backspace_outlined), tooltip: l.lockBackspace),
        ),
      ]),
    ]);
  }
}

String _mmss(Duration d) => '${d.inMinutes}:${(d.inSeconds % 60).toString().padLeft(2, '0')}';

/// Collects 6 digits and hands them to [onComplete]; shows lockout countdown from the lock controller.
class PinEntry extends ConsumerStatefulWidget {
  const PinEntry({super.key, required this.title, required this.onComplete, this.subtitle, this.allowBiometric = false, this.onBiometric});
  final String title;
  final String? subtitle;
  final Future<String?> Function(String pin) onComplete; // returns an error text, or null when accepted
  final bool allowBiometric;
  final Future<void> Function()? onBiometric;
  @override
  ConsumerState<PinEntry> createState() => _PinEntryState();
}

class _PinEntryState extends ConsumerState<PinEntry> {
  String _pin = '';
  String? _error;
  bool _busy = false;
  Timer? _tick;

  @override
  void initState() {
    super.initState();
    _tick = Timer.periodic(const Duration(seconds: 1), (_) {
      if (mounted && ref.read(lockProvider.notifier).lockoutLeft() > Duration.zero) setState(() {});
    });
  }

  @override
  void dispose() {
    _tick?.cancel();
    super.dispose();
  }

  Future<void> _digit(String d) async {
    if (_busy || _pin.length >= pinLength) return;
    HapticFeedback.selectionClick();
    setState(() {
      _pin += d;
      _error = null;
    });
    if (_pin.length == pinLength) {
      setState(() => _busy = true);
      final err = await widget.onComplete(_pin);
      if (!mounted) return;
      setState(() {
        _busy = false;
        _pin = '';
        _error = err;
      });
      if (err != null) HapticFeedback.heavyImpact();
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final left = ref.read(lockProvider.notifier).lockoutLeft();
    final out = left > Duration.zero;
    return Column(mainAxisSize: MainAxisSize.min, children: [
      Text(widget.title, textAlign: TextAlign.center, style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w700)),
      if (widget.subtitle != null) ...[
        const SizedBox(height: 6),
        Text(widget.subtitle!, textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context))),
      ],
      const SizedBox(height: Tok.s16),
      SizedBox(
        height: 40,
        child: Semantics(
          liveRegion: true,
          child: Text(out ? l.lockLockedOut(_mmss(left)) : (_error ?? ''), textAlign: TextAlign.center, style: TextStyle(color: Tok.badOf(context))),
        ),
      ),
      PinPad(
        length: _pin.length,
        enabled: !out && !_busy,
        onDigit: _digit,
        onBackspace: () => setState(() => _pin = _pin.isEmpty ? '' : _pin.substring(0, _pin.length - 1)),
        extra: widget.allowBiometric && widget.onBiometric != null && !out
            ? IconButton(onPressed: widget.onBiometric, icon: const Icon(Icons.fingerprint, size: 30), tooltip: l.lockUseBiometric)
            : null,
      ),
    ]);
  }
}

class LockScreen extends ConsumerStatefulWidget {
  const LockScreen({super.key});
  @override
  ConsumerState<LockScreen> createState() => _LockScreenState();
}

class _LockScreenState extends ConsumerState<LockScreen> {
  bool _askedBio = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (!_askedBio && ref.read(lockProvider).biometric) {
      _askedBio = true;
      WidgetsBinding.instance.addPostFrameCallback((_) => _bio());
    }
  }

  Future<void> _bio() async {
    if (!mounted) return;
    await ref.read(lockProvider.notifier).unlockWithBiometric(L.of(context).lockBiometricReason);
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final st = ref.watch(lockProvider);
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(Tok.s24),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              Icon(Icons.lock_outline, size: 40, color: Theme.of(context).colorScheme.primary),
              const SizedBox(height: Tok.s12),
              PinEntry(
                title: l.lockTitle,
                subtitle: l.lockSubtitle,
                allowBiometric: st.biometric,
                onBiometric: _bio,
                onComplete: (pin) async {
                  final r = await ref.read(lockProvider.notifier).unlock(pin);
                  return switch (r) {
                    UnlockResult.ok => null,
                    UnlockResult.lockedOut => null,
                    UnlockResult.wrong => l.lockWrong(freeTries - ref.read(lockProvider).failures),
                    UnlockResult.noPin => l.errUnknown,
                  };
                },
              ),
            ]),
          ),
        ),
      ),
    );
  }
}

/// First run (or after the PIN was removed): choose a 6-digit PIN, then type it again.
class SetPinScreen extends ConsumerStatefulWidget {
  const SetPinScreen({super.key, this.onDone});
  final VoidCallback? onDone;
  @override
  ConsumerState<SetPinScreen> createState() => _SetPinScreenState();
}

class _SetPinScreenState extends ConsumerState<SetPinScreen> {
  String? _first;

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(Tok.s24),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              Icon(Icons.pin_outlined, size: 40, color: Theme.of(context).colorScheme.primary),
              const SizedBox(height: Tok.s12),
              PinEntry(
                key: ValueKey(_first == null),
                title: _first == null ? l.lockSetTitle : l.lockConfirmTitle,
                subtitle: l.lockSetHelp,
                onComplete: (pin) async {
                  if (_first == null) {
                    setState(() => _first = pin);
                    return null;
                  }
                  if (pin != _first) {
                    setState(() => _first = null);
                    return l.lockMismatch;
                  }
                  await ref.read(lockProvider.notifier).setPin(pin);
                  widget.onDone?.call();
                  return null;
                },
              ),
            ]),
          ),
        ),
      ),
    );
  }
}

/// Owner controls always need a FRESH unlock (Part B): PIN (or biometric) right now. Returns the re-check proof the server
/// expects ({"method", "ok", "at"}), or null when cancelled / failed. Never contains the PIN.
Future<Map<String, dynamic>?> confirmOwner(BuildContext context, WidgetRef ref) async {
  final l = L.of(context);
  final lock = ref.read(lockProvider.notifier);
  if (!ref.read(lockProvider).hasPin) {
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(l.lockNeedPin)));
    return null;
  }
  return showModalBottomSheet<Map<String, dynamic>>(
    context: context,
    isScrollControlled: true,
    useSafeArea: true,
    builder: (c) => Padding(
      padding: const EdgeInsets.fromLTRB(Tok.s16, Tok.s24, Tok.s16, Tok.s24),
      child: PinEntry(
        title: l.lockConfirmOwner,
        subtitle: l.lockConfirmOwnerHelp,
        allowBiometric: ref.read(lockProvider).biometric,
        onBiometric: () async {
          if (await lock.bio.authenticate(l.lockBiometricReason) && c.mounted) {
            Navigator.pop(c, {'method': 'biometric', 'ok': true, 'at': DateTime.now().toUtc().toIso8601String()});
          }
        },
        onComplete: (pin) async {
          final r = await lock.verify(pin);
          if (r == UnlockResult.ok) {
            if (c.mounted) Navigator.pop(c, {'method': 'pin', 'ok': true, 'at': DateTime.now().toUtc().toIso8601String()});
            return null;
          }
          return r == UnlockResult.wrong ? l.lockWrong(freeTries - ref.read(lockProvider).failures) : null;
        },
      ),
    ),
  );
}
