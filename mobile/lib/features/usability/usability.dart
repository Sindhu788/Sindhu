import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/providers.dart';
import '../../core/errors.dart';
import '../../core/theme.dart';
import '../../data/grand.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/common.dart';
import '../../widgets/grand_widgets.dart';
import '../help/content.dart';
import '../research/export.dart';

// ------------------------------------------------------------------ U1 + U2 + U22 on Home
class TodayCard extends ConsumerWidget {
  const TodayCard({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    if (!flagOn(ref, 'u_today_card')) return const SizedBox.shrink();
    final l = L.of(context);
    final hi = hinglishOf(ref);
    final expert = ref.watch(uiPrefsProvider).expert;
    final t = ref.watch(todayProvider).valueOrNull?.data;
    if (t == null) return const SizedBox.shrink();
    final good = t.b('all_good');
    final c = good ? Tok.goodOf(context) : Tok.warnOf(context);
    unawaited(updateHomeWidget(ref, t));
    return Column(children: [
      Semantics(
        liveRegion: true,
        child: Card(
          color: c.withValues(alpha: 0.12),
          child: Padding(
            padding: const EdgeInsets.all(Tok.s16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Icon(good ? Icons.check_circle : Icons.info_outline, color: c),
                const SizedBox(width: Tok.s8),
                Expanded(child: Text('${l.gToday}: ${hi ? t.s('text_hi') : t.s('text_en')}', style: Theme.of(context).textTheme.titleMedium)),
              ]),
              if (flagOn(ref, 'u_traffic_lights') && (expert || !good)) ...[gap(Tok.s8), TrafficLights(t.l('lights'))],
            ]),
          ),
        ),
      ),
      gap(),
    ]);
  }
}

class WeatherCard extends ConsumerWidget {
  const WeatherCard({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    if (!flagOn(ref, 'u_weather')) return const SizedBox.shrink();
    final rg = ref.watch(regimeProvider).valueOrNull?.data;
    if (rg == null) return const SizedBox.shrink();
    final hi = hinglishOf(ref);
    return Column(children: [
      SectionCard(
        title: L.of(context).gWeather,
        trailing: const ExplainButton('regime'),
        child: Center(child: WeatherMeter(state: rg.s('state'), label: hi ? rg.s('label_hi') : rg.s('label_en'))),
      ),
      gap(),
    ]);
  }
}

// ------------------------------------------------------------------ U8 favourites
const favChoices = <(String, IconData, String)>[
  ('/research', Icons.science_outlined, 'gResearchHub'),
  ('/research/forward', Icons.timeline, 'gForward'),
  ('/research/risk', Icons.shield_outlined, 'gRisk'),
  ('/lab/wallets', Icons.account_balance_outlined, 'labwTitle'),
  ('/more/journal', Icons.receipt_long_outlined, 'journalMenu'),
  ('/more/summary', Icons.summarize_outlined, 'gSummary'),
  ('/more/health', Icons.monitor_heart_outlined, 'healthTitle'),
];

String favLabel(L l, String key) => switch (key) {
      'gResearchHub' => l.gResearchHub,
      'gForward' => l.gForward,
      'gRisk' => l.gRisk,
      'labwTitle' => l.labwTitle,
      'journalMenu' => l.journalMenu,
      'gSummary' => l.gSummary,
      _ => l.healthTitle,
    };

class FavouritesRow extends ConsumerWidget {
  const FavouritesRow({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    if (!flagOn(ref, 'u_favourites')) return const SizedBox.shrink();
    final l = L.of(context);
    final favs = ref.watch(uiPrefsProvider).favs;
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Row(children: [
        Expanded(child: Text(l.gFavourites, style: Theme.of(context).textTheme.titleSmall)),
        TextButton(onPressed: () => _edit(context, ref), child: Text(l.gEdit)),
      ]),
      if (favs.isEmpty)
        Text(l.gFavHint, style: TextStyle(color: Tok.mutedOf(context), fontSize: 12))
      else
        Wrap(spacing: Tok.s8, runSpacing: Tok.s8, children: [
          for (final f in favs)
            for (final c in favChoices.where((c) => c.$1 == f))
              ActionChip(avatar: Icon(c.$2, size: 18), label: Text(favLabel(l, c.$3)), onPressed: () => context.push(c.$1)),
        ]),
      gap(),
    ]);
  }

  void _edit(BuildContext context, WidgetRef ref) {
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (c) => Consumer(builder: (c, ref, _) {
        final favs = ref.watch(uiPrefsProvider).favs;
        final l = L.of(c);
        return ListView(shrinkWrap: true, children: [
          for (final ch in favChoices)
            CheckboxListTile(
              value: favs.contains(ch.$1),
              secondary: Icon(ch.$2),
              title: Text(favLabel(l, ch.$3)),
              onChanged: (_) => ref.read(uiPrefsProvider.notifier).toggleFav(ch.$1),
            ),
        ]);
      }),
    );
  }
}

// ------------------------------------------------------------------ U7 global search
class SearchScreen extends ConsumerStatefulWidget {
  const SearchScreen({super.key});
  @override
  ConsumerState<SearchScreen> createState() => _SearchState();
}

class _SearchState extends ConsumerState<SearchScreen> {
  final _c = TextEditingController();
  String q = '';
  Timer? _deb;
  @override
  void dispose() {
    _deb?.cancel();
    _c.dispose();
    super.dispose();
  }

  List<(String, String, String)> _local(L l, String term) {
    final t = term.toLowerCase();
    final out = <(String, String, String)>[];
    for (final g in glossary) {
      if ('${g.en} ${g.hi} ${g.textEn}'.toLowerCase().contains(t)) out.add(('glossary', g.en, '/more/glossary'));
    }
    for (final f in faqs) {
      if ('${f.qEn} ${f.qHi}'.toLowerCase().contains(t)) out.add(('help', f.qEn, '/more/help'));
    }
    return out;
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final res = q.length >= 2 ? ref.watch(searchProvider(q)) : null;
    final local = q.length >= 2 ? _local(l, q) : const <(String, String, String)>[];
    return Scaffold(
      appBar: AppBar(
        title: TextField(
          controller: _c,
          autofocus: true,
          decoration: InputDecoration(hintText: l.gSearchHint, border: InputBorder.none),
          onChanged: (v) {
            _deb?.cancel();
            _deb = Timer(const Duration(milliseconds: 350), () => setState(() => q = v.trim()));
          },
        ),
      ),
      body: ListView(padding: const EdgeInsets.all(Tok.s16), children: [
        if (q.length < 2) Text(l.gSearchHelp, style: TextStyle(color: Tok.mutedOf(context))),
        if (res != null)
          ...res.when(
            loading: () => [const Center(child: CircularProgressIndicator())],
            error: (e, _) => [Text(e is AppError ? e.message(l) : l.empty)],
            data: (d) => [
              for (final it in d.data.l('items'))
                ListTile(
                  leading: Icon(_icon(it.s('kind'))),
                  title: Text(it.s('title')),
                  subtitle: Text([it.s('kind'), if (it.s('subtitle').isNotEmpty) it.s('subtitle')].join(' · ')),
                  onTap: () => context.push(it.s('route')),
                ),
              if (d.data.l('items').isEmpty && local.isEmpty) Text(l.gNoResults),
            ],
          ),
        for (final r in local) ListTile(leading: Icon(_icon(r.$1)), title: Text(r.$2), subtitle: Text(r.$1), onTap: () => context.push(r.$3)),
      ]),
    );
  }

  static IconData _icon(String k) => switch (k) {
        'strategy' => Icons.psychology_outlined,
        'wallet' => Icons.account_balance_wallet_outlined,
        'trade' => Icons.swap_vert,
        'glossary' => Icons.menu_book_outlined,
        'help' => Icons.help_outline,
        _ => Icons.open_in_new,
      };
}

// ------------------------------------------------------------------ U16 "Kya badla?"
class ChangesScreen extends ConsumerStatefulWidget {
  const ChangesScreen({super.key});
  @override
  ConsumerState<ChangesScreen> createState() => _ChangesState();
}

class _ChangesState extends ConsumerState<ChangesScreen> {
  // fixed once per visit: a key that changed on every build would start a new request on every frame
  late final String key = () {
    final since = ref.read(uiPrefsProvider.notifier).previousOpen;
    return since.isEmpty ? DateTime.now().toUtc().subtract(const Duration(days: 1)).toIso8601String().substring(0, 16) : since;
  }();

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.gChanges)),
      body: AsyncBody<J>(
        value: ref.watch(changesProvider(key)),
        onRefresh: () => ref.refresh(changesProvider(key).future),
        builder: (c, d) => [
          Text(l.gChangesSince(utcPkt(d.s('since')))),
          gap(),
          if (d.l('items').isEmpty) Text(l.gNoChanges),
          for (final e in d.l('items'))
            ListTile(leading: const Icon(Icons.bolt_outlined), title: Text(e.s('text')), subtitle: Text(utcPkt(e.s('at')))),
        ],
      ),
    );
  }
}

// ------------------------------------------------------------------ U15 summary + U21 voice (on-device text-to-speech)
const _tts = MethodChannel('sindhu/tts');

Future<bool> speak(String text, {required bool hinglish}) async {
  try {
    return await _tts.invokeMethod<bool>('speak', {'text': text, 'lang': hinglish ? 'hi-IN' : 'en-IN'}) ?? false;
  } catch (_) {
    return false;
  }
}

Future<void> stopSpeaking() async {
  try {
    await _tts.invokeMethod<void>('stop');
  } catch (_) {}
}

class SummaryScreen extends ConsumerStatefulWidget {
  const SummaryScreen({super.key});
  @override
  ConsumerState<SummaryScreen> createState() => _SummaryState();
}

class _SummaryState extends ConsumerState<SummaryScreen> {
  String kind = 'daily';
  bool speaking = false;
  @override
  void dispose() {
    stopSpeaking();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.gSummary)),
      body: AsyncBody<J>(
        value: ref.watch(summaryProvider(kind)),
        onRefresh: () => ref.refresh(summaryProvider(kind).future),
        builder: (c, d) {
          final lines = d.raw('lines').map((e) => '$e').toList();
          return [
            SegmentedButton<String>(
              segments: [ButtonSegment(value: 'daily', label: Text(l.gDaily)), ButtonSegment(value: 'weekly', label: Text(l.gWeekly))],
              selected: {kind},
              onSelectionChanged: (s) => setState(() => kind = s.first),
            ),
            gap(),
            SectionCard(child: SelectableText(lines.join('\n'), style: const TextStyle(height: 1.5))),
            gap(),
            Wrap(spacing: Tok.s8, runSpacing: Tok.s8, children: [
              if (flagOn(ref, 'u_voice'))
                FilledButton.icon(
                  onPressed: () async {
                    if (speaking) {
                      await stopSpeaking();
                      setState(() => speaking = false);
                      return;
                    }
                    final ok = await speak(lines.join('. '), hinglish: hinglishOf(ref));
                    if (!context.mounted) return;
                    setState(() => speaking = ok);
                    if (!ok) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(l.gVoiceUnavailable)));
                  },
                  icon: Icon(speaking ? Icons.stop : Icons.record_voice_over_outlined),
                  label: Text(speaking ? l.gStop : l.gListen),
                ),
              if (flagOn(ref, 'u_export'))
                OutlinedButton.icon(
                  onPressed: () => exportFile(context, ref, '/summary/$kind/pdf', 'sindhu_${kind}_summary.pdf'),
                  icon: const Icon(Icons.picture_as_pdf_outlined),
                  label: Text(l.gExportPdf),
                ),
            ]),
            const ExportButtons(what: 'lab_trades'),
          ];
        },
      ),
    );
  }
}

// ------------------------------------------------------------------ U13 quiet hours + alert thresholds
class AlertSettingsScreen extends ConsumerStatefulWidget {
  const AlertSettingsScreen({super.key});
  @override
  ConsumerState<AlertSettingsScreen> createState() => _AlertSettingsState();
}

class _AlertSettingsState extends ConsumerState<AlertSettingsScreen> {
  Map<String, dynamic>? p;
  bool saving = false;

  Future<void> _save(Map<String, dynamic> change) async {
    setState(() => saving = true);
    try {
      final r = await ref.read(apiProvider).post('/alert_prefs', change);
      setState(() => p = r);
    } on AppError catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.message(L.of(context)))));
    } finally {
      if (mounted) setState(() => saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l.gAlertSettings)),
      body: AsyncBody<J>(
        value: ref.watch(alertPrefsProvider),
        onRefresh: () => ref.refresh(alertPrefsProvider.future),
        builder: (c, d) {
          final cur = J.of(p ?? d.m);
          final on = cur['quiet_from'] != null && cur['quiet_to'] != null;
          return [
            SwitchListTile(
              title: Text(l.gQuietHours),
              subtitle: Text(on ? l.gQuietRange(cur.i('quiet_from'), cur.i('quiet_to')) : l.gOff),
              value: on,
              onChanged: saving ? null : (v) => _save(v ? {'quiet_from': 23, 'quiet_to': 7} : {'quiet_from': null, 'quiet_to': null}),
            ),
            if (on)
              Row(children: [
                Expanded(child: _hour(l.gFrom, cur.i('quiet_from'), (h) => _save({'quiet_from': h}))),
                const SizedBox(width: Tok.s12),
                Expanded(child: _hour(l.gTo, cur.i('quiet_to'), (h) => _save({'quiet_to': h}))),
              ]),
            SwitchListTile(title: Text(l.gDecayAlerts), value: cur['decay_alerts'] != false, onChanged: saving ? null : (v) => _save({'decay_alerts': v})),
            SwitchListTile(title: Text(l.gDataAlerts), value: cur['data_alerts'] != false, onChanged: saving ? null : (v) => _save({'data_alerts': v})),
            ListTile(
              title: Text(l.gLabDailyLoss),
              subtitle: Slider(
                value: (cur.d('lab_daily_loss_pct') ?? 5).clamp(1, 20),
                min: 1,
                max: 20,
                divisions: 19,
                label: '${(cur.d('lab_daily_loss_pct') ?? 5).toStringAsFixed(0)} %',
                onChanged: saving ? null : (v) => setState(() => p = {...cur.m, 'lab_daily_loss_pct': v}),
                onChangeEnd: (v) => _save({'lab_daily_loss_pct': v.roundToDouble()}),
              ),
              trailing: Text('${(cur.d('lab_daily_loss_pct') ?? 5).toStringAsFixed(0)} %'),
            ),
            Text(l.gQuietNote, style: TextStyle(color: Tok.mutedOf(c), fontSize: 12)),
          ];
        },
      ),
    );
  }

  Widget _hour(String label, int v, ValueChanged<int> on) => DropdownButtonFormField<int>(
        value: v,
        decoration: InputDecoration(labelText: label),
        items: [for (var h = 0; h < 24; h++) DropdownMenuItem(value: h, child: Text('${h.toString().padLeft(2, '0')}:00 PKT'))],
        onChanged: saving ? null : (x) => x == null ? null : on(x),
      );
}

// ------------------------------------------------------------------ U4 glossary (school mode) + U20 offline help
class GlossaryScreen extends ConsumerWidget {
  const GlossaryScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final hi = hinglishOf(ref);
    return Scaffold(
      appBar: AppBar(title: Text(l.gGlossary)),
      body: ListView(padding: const EdgeInsets.all(Tok.s16), children: [
        for (final t in glossary)
          Card(
            margin: const EdgeInsets.only(bottom: Tok.s8),
            child: ExpansionTile(
              title: Text(hi ? t.hi : t.en),
              children: [
                Padding(
                  padding: const EdgeInsets.fromLTRB(Tok.s16, 0, Tok.s16, Tok.s16),
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(hi ? t.textHi : t.textEn, style: const TextStyle(height: 1.4)),
                    gap(Tok.s8),
                    Text(hi ? t.textEn : t.textHi, style: TextStyle(color: Tok.mutedOf(context))),
                  ]),
                ),
              ],
            ),
          ),
      ]),
    );
  }
}

class HelpScreen extends ConsumerWidget {
  const HelpScreen({super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l = L.of(context);
    final hi = hinglishOf(ref);
    return Scaffold(
      appBar: AppBar(title: Text(l.gHelp)),
      body: ListView(padding: const EdgeInsets.all(Tok.s16), children: [
        Text(l.gHelpOffline, style: TextStyle(color: Tok.mutedOf(context))),
        gap(),
        for (final f in faqs)
          Card(
            margin: const EdgeInsets.only(bottom: Tok.s8),
            child: ExpansionTile(
              title: Text(hi ? f.qHi : f.qEn),
              children: [Padding(padding: const EdgeInsets.fromLTRB(Tok.s16, 0, Tok.s16, Tok.s16), child: Text(hi ? f.aHi : f.aEn))],
            ),
          ),
        gap(),
        OutlinedButton.icon(onPressed: () => context.push('/more/glossary'), icon: const Icon(Icons.menu_book_outlined), label: Text(l.gGlossary)),
        OutlinedButton.icon(
            onPressed: () async {
              await ref.read(uiPrefsProvider.notifier).resetTour();
              if (context.mounted) context.push('/tour');
            },
            icon: const Icon(Icons.slideshow_outlined),
            label: Text(l.gTourAgain)),
      ]),
    );
  }
}

// ------------------------------------------------------------------ U5 first-run guided tour (5 slides)
class TourScreen extends ConsumerStatefulWidget {
  const TourScreen({super.key});
  @override
  ConsumerState<TourScreen> createState() => _TourState();
}

class _TourState extends ConsumerState<TourScreen> {
  final _pc = PageController();
  int i = 0;
  @override
  void dispose() {
    _pc.dispose();
    super.dispose();
  }

  Future<void> _done() async {
    await ref.read(uiPrefsProvider.notifier).finishTour();
    if (mounted) context.canPop() ? context.pop() : context.go('/home');
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final slides = [
      (Icons.psychology_outlined, l.gTour1T, l.gTour1B),
      (Icons.account_balance_wallet_outlined, l.gTour2T, l.gTour2B),
      (Icons.science_outlined, l.gTour3T, l.gTour3B),
      (Icons.timeline, l.gTour4T, l.gTour4B),
      (Icons.lock_outline, l.gTour5T, l.gTour5B),
    ];
    return Scaffold(
      body: SafeArea(
        child: Column(children: [
          Align(alignment: Alignment.topRight, child: TextButton(onPressed: _done, child: Text(l.gSkip))),
          Expanded(
            child: PageView(
              controller: _pc,
              onPageChanged: (v) => setState(() => i = v),
              children: [
                for (final s in slides)
                  Padding(
                    padding: const EdgeInsets.all(Tok.s24),
                    child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                      Icon(s.$1, size: 96, color: Tok.brandOf(context)),
                      gap(Tok.s24),
                      Text(s.$2, textAlign: TextAlign.center, style: Theme.of(context).textTheme.headlineSmall),
                      gap(),
                      Text(s.$3, textAlign: TextAlign.center, style: const TextStyle(fontSize: 16, height: 1.4)),
                    ]),
                  ),
              ],
            ),
          ),
          Row(mainAxisAlignment: MainAxisAlignment.center, children: [
            for (var k = 0; k < slides.length; k++)
              AnimatedContainer(
                duration: const Duration(milliseconds: 250),
                margin: const EdgeInsets.all(4),
                width: k == i ? 20 : 8,
                height: 8,
                decoration: BoxDecoration(color: k == i ? Tok.brandOf(context) : Tok.mutedOf(context), borderRadius: BorderRadius.circular(4)),
              ),
          ]),
          Padding(
            padding: const EdgeInsets.all(Tok.s16),
            child: SizedBox(
              width: double.infinity,
              child: FilledButton(
                onPressed: () => i == slides.length - 1 ? _done() : _pc.nextPage(duration: const Duration(milliseconds: 300), curve: Curves.easeOut),
                child: Text(i == slides.length - 1 ? l.gStart : l.gNextSlide),
              ),
            ),
          ),
        ]),
      ),
    );
  }
}

// ------------------------------------------------------------------ U18 journal notes + tags on paper trades
String noteRef(String kind, Map<String, dynamic> raw) {
  final id = '${raw['id'] ?? '${raw['symbol']}:${raw['closed_at'] ?? raw['opened_at']}'}'.replaceAll(RegExp(r'[^A-Za-z0-9_.:-]'), '_');
  return '$kind:${id.length > 80 ? id.substring(0, 80) : id}';
}

Future<void> showNoteSheet(BuildContext context, WidgetRef ref, String refId, String title) async {
  if (!flagOn(ref, 'u_journal_notes')) return;
  final l = L.of(context);
  final api = ref.read(apiProvider);
  final note = TextEditingController();
  final tags = <String>{};
  try {
    final r = await api.get('/notes?ref=${Uri.encodeComponent(refId)}');
    final items = (r.data['items'] as List?) ?? const [];
    if (items.isNotEmpty) {
      final it = J.of(items.first);
      note.text = it.s('note');
      tags.addAll(it.raw('tags').map((e) => '$e'));
    }
  } catch (_) {}
  if (!context.mounted) return;
  const choices = ['fomo', 'news', 'late-entry', 'good-setup', 'lesson', 'mistake'];
  await showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    builder: (c) => StatefulBuilder(
      builder: (c, set) => Padding(
        padding: EdgeInsets.fromLTRB(Tok.s16, 0, Tok.s16, MediaQuery.of(c).viewInsets.bottom + Tok.s16),
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(title, style: Theme.of(c).textTheme.titleMedium),
          gap(),
          TextField(controller: note, maxLength: 1000, maxLines: 4, decoration: InputDecoration(labelText: l.gNote, border: const OutlineInputBorder())),
          Wrap(spacing: 6, children: [
            for (final t in choices)
              FilterChip(label: Text(t), selected: tags.contains(t), onSelected: (v) => set(() => v ? tags.add(t) : tags.remove(t))),
          ]),
          gap(),
          SizedBox(
            width: double.infinity,
            child: FilledButton(
              onPressed: () async {
                try {
                  await api.post('/notes', {'ref': refId, 'note': note.text, 'tags': tags.toList()});
                  if (c.mounted) Navigator.of(c).pop();
                } on AppError catch (e) {
                  if (c.mounted) ScaffoldMessenger.of(c).showSnackBar(SnackBar(content: Text(e.message(l))));
                }
              },
              child: Text(l.gSave),
            ),
          ),
        ]),
      ),
    ),
  );
  note.dispose();
}

// ------------------------------------------------------------------ U6 home-screen widget data (read by the Android widget)
const _widgetChannel = MethodChannel('sindhu/widget');

Future<void> updateHomeWidget(WidgetRef ref, J today) async {
  if (!flagOn(ref, 'u_widget')) return;
  try {
    final p = ref.read(prefsProvider);
    final ft = ref.read(forwardTestProvider).valueOrNull?.data;
    final status = today.b('all_good') ? 'All good' : '${today.i('to_check')} to check';
    final lines = await widgetLines(ref);
    if (p.getString('widget_status') == status && ft == null && lines == null) return;
    await p.setString('widget_status', status);
    if (ft != null) await p.setString('widget_days', '${ft.i('days_remaining')}');
    if (lines != null) {
      await p.setString('widget_edge', lines.$1);
      await p.setString('widget_today', lines.$2);
    }
    await p.setString('widget_updated', DateTime.now().toUtc().toIso8601String());
    await _widgetChannel.invokeMethod<void>('update');
  } catch (_) {}
}

/// GGM M2: two extra widget lines from /ggm/widget: "Day X/90 · Pass 0/45" and today's paper P&L (MAIN and LAB kept separate).
Future<(String, String)?> widgetLines(WidgetRef ref) async {
  try {
    final w = J.of((await ref.read(apiProvider).get('/ggm/widget')).data);
    return widgetText(w);
  } catch (_) {
    return null;
  }
}

/// Pure (unit-tested) text of the widget lines.
(String, String) widgetText(J w) {
  final t = w.o('today');
  String m(num? v) => v == null ? '--' : '${v >= 0.005 ? '+' : (v <= -0.005 ? '-' : '')}\$${v.abs().toStringAsFixed(2)}';
  return (
    'Forward day ${w.i('forward_day')}/${w.i('forward_days_total', 90)} · Pass ${w.i('passing')}/${w.i('total')}',
    'Today MAIN ${m(t.d('main_pnl'))} · LAB ${m(t.d('lab_pnl'))}',
  );
}
