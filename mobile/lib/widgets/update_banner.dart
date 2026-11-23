import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../app/providers.dart';
import '../core/config.dart';
import '../core/theme.dart';
import '../core/update_check.dart';
import '../l10n/app_localizations.dart';

/// Mobile P3 Part E: a non-blocking banner when a newer app exists; a full "update needed" screen only when this app is older than
/// the server's min_supported_version. Nothing is downloaded or installed automatically (docs/INSTALL_ON_PHONE.md says how).
class UpdateGate extends ConsumerStatefulWidget {
  const UpdateGate({super.key, required this.child});
  final Widget child;
  @override
  ConsumerState<UpdateGate> createState() => _UpdateGateState();
}

class _UpdateGateState extends ConsumerState<UpdateGate> {
  bool _hidden = false;

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final info = ref.watch(updateProvider);
    if (UpdateCheck.mustUpdate(info)) return ForceUpdateView(latest: info!.latest, minSupported: info.minSupported);
    final show = !_hidden && UpdateCheck.available(info);
    return Column(children: [
      if (show)
        Material(
          color: Theme.of(context).colorScheme.primary.withValues(alpha: 0.14),
          child: SafeArea(
            bottom: false,
            child: Padding(
              padding: const EdgeInsets.fromLTRB(Tok.s16, Tok.s8, Tok.s4, Tok.s8),
              child: Row(children: [
                const Icon(Icons.system_update_alt, size: 20),
                const SizedBox(width: Tok.s8),
                Expanded(child: Text(l.updateAvailable(info!.latest, AppConfig.appVersion), style: const TextStyle(fontSize: 13))),
                IconButton(onPressed: () => setState(() => _hidden = true), icon: const Icon(Icons.close, size: 18), tooltip: l.updateDismiss),
              ]),
            ),
          ),
        ),
      Expanded(child: show ? MediaQuery.removePadding(context: context, removeTop: true, child: widget.child) : widget.child),
    ]);
  }
}

class ForceUpdateView extends StatelessWidget {
  const ForceUpdateView({super.key, required this.latest, required this.minSupported});
  final String latest, minSupported;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(Tok.s24),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              Icon(Icons.system_update, size: 48, color: Tok.warnOf(context)),
              const SizedBox(height: Tok.s16),
              Text(l.updateNeededTitle, textAlign: TextAlign.center, style: Theme.of(context).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.w700)),
              const SizedBox(height: Tok.s8),
              Text(l.updateNeededBody(AppConfig.appVersion, minSupported, latest), textAlign: TextAlign.center),
            ]),
          ),
        ),
      ),
    );
  }
}
