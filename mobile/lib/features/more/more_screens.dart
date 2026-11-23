import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/config.dart';
import '../../core/theme.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/common.dart';
import '../../data/grand.dart';
import 'security_settings.dart';

class MoreScreen extends StatelessWidget {
  const MoreScreen({super.key});
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final items = [
      (Icons.school_outlined, l.schoolTitle, '/more/school'),
      (Icons.monitor_heart_outlined, l.healthTitle, '/more/health'),
      (Icons.notifications_outlined, l.alertsTitle, '/more/alerts'),
      (Icons.report_gmailerrorred_outlined, l.zAlertsTitle, '/more/ggm-alerts'),
      (Icons.devices_other, l.zDevices, '/more/devices'),
      (Icons.receipt_long_outlined, l.journalMenu, '/more/journal'),
      (Icons.summarize_outlined, l.gSummary, '/more/summary'),
      (Icons.notifications_paused_outlined, l.gAlertSettings, '/more/alert-settings'),
      (Icons.backup_outlined, l.gBackup, '/more/backup'),
      (Icons.menu_book_outlined, l.gGlossary, '/more/glossary'),
      (Icons.help_outline, l.gHelp, '/more/help'),
      (Icons.settings_outlined, l.settingsTitle, '/more/settings'),
      (Icons.info_outline, l.aboutTitle, '/more/about'),
    ];
    return Scaffold(
      appBar: AppBar(title: Text(l.moreTitle)),
      body: ListView(padding: const EdgeInsets.all(Tok.s16), children: [
        for (final it in items)
          Card(
            margin: const EdgeInsets.only(bottom: Tok.s8),
            child: ListTile(
              leading: Icon(it.$1),
              title: Text(it.$2),
              trailing: const Icon(Icons.chevron_right),
              onTap: () {
                tapHaptic();
                context.push(it.$3);
              },
            ),
          ),
        gap(),
        Text(l.paperOnly, textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context))),
      ]),
    );
  }
}

class HealthScreen extends ConsumerWidget {
  const HealthScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.healthTitle)),
      body: AsyncBody<HealthData>(
        value: ref.watch(healthProvider),
        onRefresh: () => ref.refresh(healthProvider.future),
        builder: (context, h) => [
          SectionCard(
            child: Column(children: [
              KV(l.healthHeartbeat, h.heartbeat),
              KV(l.healthTracker, h.tracker),
              KV(l.healthBackup, h.backupText),
              KV(l.healthFresh, h.freshCandle),
              KV(l.healthCommit, h.commit),
              KV(l.healthCron, h.cronText, color: h.cronOk == null ? Tok.warnOf(context) : (h.cronOk! ? Tok.goodOf(context) : Tok.badOf(context))),
              KV(l.homeAlerts, '${h.openAlerts}', color: h.openAlerts > 0 ? Tok.warnOf(context) : Tok.goodOf(context)),
              if (h.backfilled.isNotEmpty) KV(l.labBackfilled, h.backfilled.join(', ')),
            ]),
          ),
          gap(),
          SectionCard(
            title: l.healthChecks,
            child: Column(children: [
              for (final c in h.checks)
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(c.ok ? Icons.check_circle : Icons.error, color: c.ok ? Tok.goodOf(context) : Tok.badOf(context),
                      semanticLabel: c.ok ? l.healthOk : l.healthProblem),
                  title: Text(c.title),
                  subtitle: Text(c.detail),
                ),
            ]),
          ),
          SourceText('/api/mobile/v1/system/health · ${h.nowText}'),
        ],
      ),
    );
  }
}

class AlertsScreen extends ConsumerWidget {
  const AlertsScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.alertsTitle)),
      body: AsyncBody<List<AlertItem>>(
        value: ref.watch(alertsProvider),
        onRefresh: () => ref.refresh(alertsProvider.future),
        builder: (context, items) => [
          if (items.isEmpty) MessageView(icon: Icons.check_circle_outline, text: l.alertsNone),
          for (final a in items)
            Card(
              margin: const EdgeInsets.only(bottom: Tok.s8),
              child: ListTile(
                leading: Icon(a.open ? Icons.warning_amber : Icons.check_circle_outline, color: a.open ? Tok.warnOf(context) : Tok.goodOf(context)),
                title: Text(a.title, style: const TextStyle(fontWeight: FontWeight.w600)),
                subtitle: Text([a.detail, '${a.open ? l.alertsOpen : l.alertsResolved}: ${a.open ? a.openedText : a.resolvedText}'].where((s) => s.isNotEmpty).join('\n')),
                isThreeLine: true,
              ),
            ),
          const SourceText('/api/mobile/v1/alerts (same as the Telegram alerts)'),
        ],
      ),
    );
  }
}

class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final prefs = ref.watch(prefsStateProvider);
    final notifier = ref.read(prefsStateProvider.notifier);
    final me = ref.watch(meProvider).valueOrNull?.data;
    return Scaffold(
      appBar: AppBar(title: Text(l.settingsTitle)),
      body: ListView(padding: const EdgeInsets.all(Tok.s16), children: [
        SectionCard(
          title: l.settingsLanguage,
          child: SegmentedButton<bool>(
            segments: [ButtonSegment(value: false, label: Text(l.settingsLangEn)), ButtonSegment(value: true, label: Text(l.settingsLangHi))],
            selected: {notifier.hinglish},
            onSelectionChanged: (s) => notifier.setHinglish(s.first),
          ),
        ),
        gap(),
        SectionCard(
          child: SwitchListTile(
            contentPadding: EdgeInsets.zero,
            title: Text(l.gExpertMode),
            subtitle: Text(l.gExpertHelp),
            value: ref.watch(uiPrefsProvider).expert,
            onChanged: (v) => ref.read(uiPrefsProvider.notifier).setExpert(v),
          ),
        ),
        gap(),
        SectionCard(
          title: l.settingsTheme,
          child: SegmentedButton<ThemeMode>(
            segments: [
              ButtonSegment(value: ThemeMode.dark, label: Text(l.settingsThemeDark)),
              ButtonSegment(value: ThemeMode.light, label: Text(l.settingsThemeLight)),
              ButtonSegment(value: ThemeMode.system, label: Text(l.settingsThemeSystem)),
            ],
            selected: {prefs.theme},
            onSelectionChanged: (s) => notifier.setTheme(s.first),
          ),
        ),
        gap(),
        SectionCard(
          child: SwitchListTile(
            contentPadding: EdgeInsets.zero,
            title: Text(l.settingsSecure),
            subtitle: Text(l.settingsSecureHelp),
            value: prefs.secure,
            onChanged: notifier.setSecure,
          ),
        ),
        gap(),
        const SecuritySection(),
        gap(),
        const UpdateSection(),
        gap(),
        SectionCard(
          title: l.pushTitle,
          child: Text(AppConfig.pushEnabled ? l.pushOn : l.pushOff, style: TextStyle(color: Tok.mutedOf(context))),
        ),
        gap(),
        SectionCard(
          title: l.settingsDevice,
          child: Column(children: [
            KV(l.pairDeviceName, me?.name ?? '--'),
            KV(l.settingsPairedSince, me == null ? '--' : utcPkt(me.createdAt)),
            KV(l.settingsVersion, '${AppConfig.appVersion} (${AppConfig.buildNumber})'),
            KV(l.settingsCommit, me?.serverCommit ?? '--'),
            KV(l.settingsPrivacy, AppConfig.privacyUrl),
          ]),
        ),
        gap(),
        OutlinedButton.icon(
          icon: const Icon(Icons.copy),
          label: Text(l.settingsCopyDiag),
          onPressed: () async {
            // No token, no device id: only versions, language, theme and the time.
            final diag = 'SINDHU app ${AppConfig.appVersion}+${AppConfig.buildNumber} env=${AppConfig.env} server=${me?.serverCommit ?? '?'} '
                'lang=${notifier.hinglish ? 'hinglish' : 'en'} theme=${prefs.theme.name} at=${DateTime.now().toUtc().toIso8601String()}';
            await Clipboard.setData(ClipboardData(text: diag));
            if (context.mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(l.settingsCopied)));
          },
        ),
        gap(),
        FilledButton.icon(
          style: FilledButton.styleFrom(backgroundColor: Theme.of(context).colorScheme.error),
          icon: const Icon(Icons.link_off),
          label: Text(l.settingsUnpair),
          onPressed: () async {
            final ok = await showDialog<bool>(
              context: context,
              builder: (c) => AlertDialog(
                content: Text(l.settingsUnpairConfirm),
                actions: [
                  TextButton(onPressed: () => Navigator.pop(c, false), child: Text(l.cancel)),
                  FilledButton(onPressed: () => Navigator.pop(c, true), child: Text(l.settingsUnpair)),
                ],
              ),
            );
            if (ok == true) {
              await ref.read(apiProvider).forget();
              if (context.mounted) context.go('/pair');
            }
          },
        ),
        gap(),
        Text(l.paperOnly, textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context))),
      ]),
    );
  }
}

class AboutScreen extends StatelessWidget {
  const AboutScreen({super.key});
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.aboutTitle)),
      body: ListView(padding: const EdgeInsets.all(Tok.s24), children: [
        Image.asset('assets/brand/splash.png', height: 120, semanticLabel: 'SINDHU'),
        Text(l.appName, textAlign: TextAlign.center, style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700)),
        Text(l.aboutPublisher, textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context))),
        Text('${AppConfig.appVersion} (${AppConfig.buildNumber})', textAlign: TextAlign.center, style: TextStyle(color: Tok.mutedOf(context))),
        gap(Tok.s24),
        Text(l.aboutBody),
        gap(Tok.s24),
        OutlinedButton.icon(
          icon: const Icon(Icons.article_outlined),
          label: Text(l.aboutLicenses),
          onPressed: () => showLicensePage(context: context, applicationName: 'SINDHU', applicationVersion: AppConfig.appVersion, applicationLegalese: 'SINDHU Intelligent Systems. Inter font: SIL Open Font License.'),
        ),
      ]),
    );
  }
}
