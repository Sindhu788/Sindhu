import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/providers.dart';
import '../../core/app_lock.dart';
import '../../core/config.dart';
import '../../core/theme.dart';
import '../../core/update_check.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/common.dart';
import '../lock/lock_screen.dart';

/// Settings -> App lock (Part C): change PIN, biometric on/off, lock now. Works offline.
class SecuritySection extends ConsumerWidget {
  const SecuritySection({super.key});

  Future<void> _changePin(BuildContext context, WidgetRef ref) async {
    final l = L.of(context);
    final proof = await confirmOwner(context, ref);          // the current PIN first
    if (proof == null || !context.mounted) return;
    final done = await Navigator.of(context).push<bool>(MaterialPageRoute(
      fullscreenDialog: true,
      builder: (c) => SetPinScreen(onDone: () => Navigator.pop(c, true)),
    ));
    if (done == true && context.mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(l.lockPinChanged)));
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final st = ref.watch(lockProvider);
    final c = ref.read(lockProvider.notifier);
    return SectionCard(
      title: l.lockSettingsTitle,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(l.lockSettingsHelp, style: TextStyle(color: Tok.mutedOf(context), fontSize: 13)),
        ListTile(
          contentPadding: EdgeInsets.zero,
          leading: const Icon(Icons.pin_outlined),
          title: Text(st.hasPin ? l.lockChangePin : l.lockSetTitle),
          onTap: () => _changePin(context, ref),
        ),
        SwitchListTile(
          contentPadding: EdgeInsets.zero,
          secondary: const Icon(Icons.fingerprint),
          title: Text(l.lockBiometric),
          subtitle: Text(l.lockBiometricHelp),
          value: st.biometric,
          onChanged: !st.hasPin
              ? null
              : (on) async {
                  if (on && !await c.bio.available()) {
                    if (context.mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(l.lockBiometricMissing)));
                    return;
                  }
                  await c.setBiometric(on);
                },
        ),
        ListTile(
          contentPadding: EdgeInsets.zero,
          leading: const Icon(Icons.lock_outline),
          title: Text(l.lockNow),
          enabled: st.hasPin,
          onTap: c.lockNow,
        ),
        KV(l.lockAuto, l.lockAutoValue(backgroundLockAfter.inSeconds)),
      ]),
    );
  }
}

/// Settings -> Updates (Part E): current / latest version and a manual "Check for updates".
class UpdateSection extends ConsumerStatefulWidget {
  const UpdateSection({super.key});
  @override
  ConsumerState<UpdateSection> createState() => _UpdateSectionState();
}

class _UpdateSectionState extends ConsumerState<UpdateSection> {
  bool _busy = false;

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final info = ref.watch(updateProvider);
    final last = ref.read(updateCheckProvider).lastChecked();
    return SectionCard(
      title: l.updateTitle,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        KV(l.updateThis, AppConfig.appVersion),
        KV(l.updateLatest, info?.latest ?? '--'),
        KV(l.updateChecked, last == null ? '--' : agoText(last)),
        if (info != null && info.notes.isNotEmpty) Text(info.notes, style: TextStyle(color: Tok.mutedOf(context), fontSize: 13)),
        gap(Tok.s8),
        Text(UpdateCheck.available(info) ? l.updateAvailable(info!.latest, AppConfig.appVersion) : l.updateNone,
            style: const TextStyle(fontWeight: FontWeight.w600)),
        gap(Tok.s8),
        OutlinedButton.icon(
          onPressed: _busy
              ? null
              : () async {
                  setState(() => _busy = true);
                  await ref.read(updateProvider.notifier).refresh(force: true);
                  if (mounted) setState(() => _busy = false);
                },
          icon: _busy ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2)) : const Icon(Icons.refresh),
          label: Text(l.updateCheckNow),
        ),
      ]),
    );
  }
}
