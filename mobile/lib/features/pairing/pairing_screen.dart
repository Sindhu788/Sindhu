import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/errors.dart';
import '../../core/startup.dart';
import '../../core/theme.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/common.dart';

/// Pairing with the 6-digit code from the web dashboard: big on-screen keypad, clear errors, a short success animation.
class PairingScreen extends ConsumerStatefulWidget {
  const PairingScreen({super.key});
  @override
  ConsumerState<PairingScreen> createState() => _PairingState();
}

class _PairingState extends ConsumerState<PairingScreen> {
  String _code = '';
  final _name = TextEditingController(text: 'My phone');
  bool _busy = false, _done = false;
  String? _error;

  void _key(String k) {
    HapticFeedback.lightImpact();
    setState(() {
      _error = null;
      if (k == '<') {
        if (_code.isNotEmpty) _code = _code.substring(0, _code.length - 1);
      } else if (_code.length < 6) {
        _code += k;
      }
    });
    if (_code.length == 6) _pair();
  }

  Future<void> _pair() async {
    final l = L.of(context);
    setState(() => _busy = true);
    try {
      await ref.read(apiProvider).pair(_code, _name.text.trim().isEmpty ? 'My phone' : _name.text.trim());
      HapticFeedback.mediumImpact();
      setState(() => _done = true);
      await Future<void>.delayed(const Duration(milliseconds: 900));
      if (mounted) context.go('/home');
    } on AppError catch (e) {
      HapticFeedback.heavyImpact();
      setState(() {
        _error = switch (e.kind) {
          ErrorKind.locked || ErrorKind.rateLimited => l.pairLocked,
          ErrorKind.network || ErrorKind.server => e.message(l),
          _ => l.pairWrong,
        };
        _code = '';
      });
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final prefs = ref.watch(prefsStateProvider.notifier);
    final server = ref.watch(serverStatusProvider);
    return Scaffold(
      appBar: AppBar(title: Text(l.pairTitle), actions: [
        TextButton(
          onPressed: () => prefs.setHinglish(!prefs.hinglish),
          child: Text(prefs.hinglish ? l.settingsLangEn : l.settingsLangHi),
        ),
      ]),
      body: SafeArea(
        child: AnimatedSwitcher(
          duration: const Duration(milliseconds: 350),
          child: _done
              ? Center(
                  key: const ValueKey('done'),
                  child: Column(mainAxisSize: MainAxisSize.min, children: [
                    TweenAnimationBuilder<double>(
                      tween: Tween(begin: 0.4, end: 1),
                      duration: const Duration(milliseconds: 500),
                      curve: Curves.elasticOut,
                      builder: (_, v, child) => Transform.scale(scale: v, child: child),
                      child: Icon(Icons.check_circle, size: 96, color: Tok.goodOf(context)),
                    ),
                    const SizedBox(height: Tok.s12),
                    Text(l.pairSuccess, style: Theme.of(context).textTheme.headlineSmall),
                  ]),
                )
              : ListView(key: const ValueKey('form'), padding: const EdgeInsets.all(Tok.s16), children: [
                  Text(l.pairHelp),
                  gap(Tok.s16),
                  // P5-CI: calm note while the free server wakes up or is not reachable (the app itself is already usable)
                  if (server == ServerState.waking || server == ServerState.offline) ...[
                    Container(
                      key: const Key('serverNote'),
                      padding: const EdgeInsets.all(Tok.s12),
                      decoration: BoxDecoration(color: Tok.surfaceHighOf(context), borderRadius: BorderRadius.circular(10)),
                      child: Row(children: [
                        Icon(server == ServerState.waking ? Icons.hourglass_empty : Icons.cloud_off, color: Tok.mutedOf(context)),
                        const SizedBox(width: Tok.s12),
                        Expanded(child: Text(server == ServerState.waking ? '${l.waking} ${l.wakingHelp}' : l.errNetwork)),
                        if (server == ServerState.offline)
                          TextButton(onPressed: () => ref.read(serverStatusProvider.notifier).retry(), child: Text(l.retry)),
                      ]),
                    ),
                    gap(),
                  ],
                  Semantics(
                    label: '${l.pairTitle}: ${_code.length} / 6',
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        for (var i = 0; i < 6; i++)
                          Container(
                            width: 42,
                            height: 54,
                            margin: const EdgeInsets.symmetric(horizontal: 4),
                            alignment: Alignment.center,
                            decoration: BoxDecoration(
                              color: Tok.surfaceHighOf(context),
                              borderRadius: BorderRadius.circular(10),
                              border: Border.all(
                                  color: i == _code.length ? Theme.of(context).colorScheme.primary : Colors.transparent, width: 2),
                            ),
                            child: Text(i < _code.length ? _code[i] : '', style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w700)),
                          ),
                      ],
                    ),
                  ),
                  if (_error != null) ...[
                    gap(),
                    Text(_error!, key: const Key('pairError'), textAlign: TextAlign.center, style: TextStyle(color: Theme.of(context).colorScheme.error)),
                  ],
                  if (_busy) const Padding(padding: EdgeInsets.all(Tok.s12), child: Center(child: CircularProgressIndicator())),
                  gap(),
                  _Keypad(onKey: _busy ? null : _key),
                  gap(),
                  TextField(controller: _name, maxLength: 40, decoration: InputDecoration(labelText: l.pairDeviceName)),
                  Text(l.paperOnly, textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context))),
                ]),
        ),
      ),
    );
  }
}

class _Keypad extends StatelessWidget {
  const _Keypad({required this.onKey});
  final void Function(String)? onKey;
  @override
  Widget build(BuildContext context) {
    const keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', '<'];
    return GridView.count(
      crossAxisCount: 3,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      childAspectRatio: 1.9,
      mainAxisSpacing: 8,
      crossAxisSpacing: 8,
      children: [
        for (final k in keys)
          k.isEmpty
              ? const SizedBox.shrink()
              : Semantics(
                  button: true,
                  label: k == '<' ? 'Delete' : k,
                  child: Material(
                    color: Tok.surfaceHighOf(context),
                    borderRadius: BorderRadius.circular(Tok.radius),
                    child: InkWell(
                      key: Key('key_$k'),
                      borderRadius: BorderRadius.circular(Tok.radius),
                      onTap: onKey == null ? null : () => onKey!(k),
                      child: Center(
                        child: k == '<'
                            ? const Icon(Icons.backspace_outlined)
                            : Text(k, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w600)),
                      ),
                    ),
                  ),
                ),
      ],
    );
  }
}
