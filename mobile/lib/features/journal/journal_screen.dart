import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/providers.dart';
import '../../core/errors.dart';
import '../../core/theme.dart';
import '../../data/models.dart';
import '../../l10n/app_localizations.dart';
import '../../widgets/common.dart';

/// Journal & positions: infinite scroll over the server's latest 500 events, filters (wallet, event, UTC day), detail sheet.
class JournalScreen extends ConsumerStatefulWidget {
  const JournalScreen({super.key});
  @override
  ConsumerState<JournalScreen> createState() => _JournalState();
}

class _JournalState extends ConsumerState<JournalScreen> {
  final _items = <JournalItem>[];
  int _page = 0;
  bool _hasMore = true, _loading = false, _offline = false;
  AppError? _error;
  String _event = '', _wallet = '', _day = '';
  final _scroll = ScrollController();

  @override
  void initState() {
    super.initState();
    _scroll.addListener(() {
      if (_scroll.position.pixels > _scroll.position.maxScrollExtent - 400) _more();
    });
    _reload();
  }

  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  Future<void> _reload() async {
    setState(() {
      _items.clear();
      _page = 0;
      _hasMore = true;
      _error = null;
    });
    await _more();
  }

  Future<void> _more() async {
    if (_loading || !_hasMore) return;
    setState(() => _loading = true);
    try {
      final r = await ref.read(repoProvider).journal(_page + 1, wallet: _wallet, event: _event, day: _day);
      setState(() {
        _items.addAll(r.data.items);
        _page = r.data.page;
        _hasMore = r.data.hasMore;
        _offline = r.offline;
      });
    } on AppError catch (e) {
      setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    const events = ['open', 'close', 'shadow', 'rejected'];
    return Scaffold(
      appBar: AppBar(title: Text(l.journalTitle), actions: [
        IconButton(
          tooltip: l.journalDate,
          icon: const Icon(Icons.calendar_today_outlined),
          onPressed: () async {
            final now = DateTime.now().toUtc();
            final d = await showDatePicker(context: context, firstDate: DateTime.utc(2026, 1, 1), lastDate: now, initialDate: now);
            if (d != null) {
              _day = '${d.year.toString().padLeft(4, '0')}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';
              _reload();
            }
          },
        ),
      ]),
      body: RefreshIndicator(
        onRefresh: _reload,
        child: ListView.builder(
          controller: _scroll,
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.fromLTRB(Tok.s16, 0, Tok.s16, Tok.s24),
          itemCount: _items.length + 2,
          itemBuilder: (context, i) {
            if (i == 0) {
              return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                SingleChildScrollView(
                  scrollDirection: Axis.horizontal,
                  child: Row(children: [
                    for (final e in ['', ...events])
                      Padding(
                        padding: const EdgeInsets.only(right: 6),
                        child: ChoiceChip(
                          label: Text(e.isEmpty ? l.journalAll : e),
                          selected: _event == e,
                          onSelected: (_) {
                            tapHaptic();
                            _event = e;
                            _reload();
                          },
                        ),
                      ),
                    FilterChip(
                      label: Text('${l.journalWallet}: ${_wallet.isEmpty ? l.journalAll : 'MAIN'}'),
                      selected: _wallet.isNotEmpty,
                      onSelected: (on) {
                        _wallet = on ? 'MAIN_WALLET' : '';
                        _reload();
                      },
                    ),
                    if (_day.isNotEmpty) ...[
                      const SizedBox(width: 6),
                      InputChip(label: Text(_day), onDeleted: () {
                        _day = '';
                        _reload();
                      }),
                    ],
                  ]),
                ),
                Text(_offline ? '${l.journalWindow} · ${l.offlineBanner}' : l.journalWindow,
                    style: TextStyle(fontSize: 11, color: _offline ? Tok.warnOf(context) : Tok.mutedOf(context))),
                gap(Tok.s8),
              ]);
            }
            if (i == _items.length + 1) {
              if (_error != null && _items.isEmpty) {
                return SizedBox(height: 400, child: MessageView(icon: Icons.wifi_off, text: _error!.message(l), onRetry: _reload));
              }
              if (_loading) return const Padding(padding: EdgeInsets.all(Tok.s16), child: Center(child: CircularProgressIndicator()));
              if (_items.isEmpty) return SizedBox(height: 300, child: MessageView(icon: Icons.inbox_outlined, text: l.empty));
              return const SizedBox(height: Tok.s24);
            }
            return JournalTile(_items[i - 1]);
          },
        ),
      ),
    );
  }
}

class JournalTile extends StatelessWidget {
  const JournalTile(this.j, {super.key});
  final JournalItem j;
  @override
  Widget build(BuildContext context) {
    final l = L.of(context);
    final c = switch (j.event) { 'open' => Tok.goodOf(context), 'close' => Theme.of(context).colorScheme.primary, 'rejected' => Tok.badOf(context), _ => Tok.mutedOf(context) };
    return Card(
      margin: const EdgeInsets.only(bottom: Tok.s8),
      child: ListTile(
        leading: CircleAvatar(radius: 18, backgroundColor: c.withValues(alpha: 0.15), child: Text(j.event.isEmpty ? '?' : j.event[0].toUpperCase(), style: TextStyle(color: c, fontWeight: FontWeight.w700))),
        title: Text('${j.symbol} · ${j.side} · ${j.timeframe}', maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontWeight: FontWeight.w600)),
        subtitle: Text('${j.strategy}\n${utcPkt(j.createdAt)}', maxLines: 2, overflow: TextOverflow.ellipsis),
        isThreeLine: true,
        onTap: () => showDetailSheet(context, title: '${j.symbol} · ${j.event}', rows: [
          (l.journalEvent, j.event),
          (l.journalWallet, j.walletId),
          ('Strategy', j.strategy),
          (l.posSide, j.side),
          (l.posEntry, price(j.price)),
          (l.posStop, price(j.stop)),
          (l.posTarget, price(j.target)),
          (l.posTime, utcPkt(j.createdAt)),
          (l.posReason, j.reason),
          for (final g in j.gates) ('${l.posGates}: ${g.key}', g.value),
        ]),
      ),
    );
  }
}

/// Bottom sheet with simple "label: value" rows (entry, exit, reason, gates in plain words).
void showDetailSheet(BuildContext context, {required String title, required List<(String, String)> rows}) {
  tapHaptic();
  showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    builder: (ctx) => DraggableScrollableSheet(
      expand: false,
      initialChildSize: 0.6,
      maxChildSize: 0.92,
      builder: (ctx, sc) => ListView(controller: sc, padding: const EdgeInsets.fromLTRB(Tok.s16, 0, Tok.s16, Tok.s24), children: [
        Text(title, style: Theme.of(ctx).textTheme.titleLarge),
        gap(),
        for (final r in rows) if (r.$2.isNotEmpty && r.$2 != '--') KV(r.$1, r.$2),
      ]),
    ),
  );
}
