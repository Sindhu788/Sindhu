import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../app/providers.dart';
import '../core/api.dart';

/// Grand plan screens (research, risk, usability) read their API answers through this small map wrapper instead of one model class
/// per endpoint: every getter is null-safe and type-tolerant, so a missing or renamed field shows "--" instead of crashing.
class J {
  const J(this.m);
  final Map<String, dynamic> m;
  static J of(Object? v) => J(v is Map<String, dynamic> ? v : (v is Map ? v.map((k, x) => MapEntry('$k', x)) : const {}));
  Object? operator [](String k) => m[k];
  String s(String k, [String d = '']) => m[k] == null ? d : '${m[k]}';
  double? d(String k) => m[k] is num ? (m[k] as num).toDouble() : double.tryParse('${m[k] ?? ''}');
  int i(String k, [int def = 0]) => m[k] is num ? (m[k] as num).toInt() : int.tryParse('${m[k] ?? ''}') ?? def;
  bool b(String k) => m[k] == true;
  J o(String k) => J.of(m[k]);
  List<J> l(String k) => (m[k] is List ? m[k] as List : const []).map(J.of).toList();
  List<Object?> raw(String k) => m[k] is List ? m[k] as List : const [];
  bool has(String k) => m[k] != null;
}

extension GrandRepo on Api {
  Future<Loaded<J>> j(String path) async => (await get(path)).map(J.of);
}

Loaded<J> _l(Loaded<Map<String, dynamic>> x) => x.map(J.of);

final _api = Provider((ref) => ref.watch(apiProvider));
AutoDisposeFutureProvider<Loaded<J>> _p(String path) => FutureProvider.autoDispose<Loaded<J>>((ref) async => _l(await ref.watch(_api).get(path)));

final integrityProvider = _p('/research/integrity');
final preregProvider = _p('/research/prereg');
final healthCardsProvider = _p('/research/health');
final readinessProvider = _p('/risk/readiness');
final decayProvider = _p('/risk/decay');
final breakersProvider = _p('/risk/breakers');
final portfolioProvider = _p('/risk/portfolio');
final regimeProvider = _p('/risk/regime');
final signalsProvider = _p('/risk/signals');
final dataQualityProvider = _p('/risk/data_quality');
final forwardTestProvider = _p('/forward_test');
final backupProvider = _p('/ops/backup');
final todayProvider = _p('/today');
final alertPrefsProvider = _p('/alert_prefs');
final notesProvider = _p('/notes');

final healthCardProvider =
    FutureProvider.autoDispose.family<Loaded<J>, String>((ref, id) async => _l(await ref.watch(_api).get('/research/health/${Uri.encodeComponent(id)}')));
final explorerProvider =
    FutureProvider.autoDispose.family<Loaded<J>, String>((ref, id) async => _l(await ref.watch(_api).get('/research/explorer/${Uri.encodeComponent(id)}')));
final experimentsProvider = FutureProvider.autoDispose
    .family<Loaded<J>, (String, int)>((ref, k) async => _l(await ref.watch(_api).get('/research/experiments?kind=${Uri.encodeComponent(k.$1)}&page=${k.$2}')));
final summaryProvider =
    FutureProvider.autoDispose.family<Loaded<J>, String>((ref, kind) async => _l(await ref.watch(_api).get('/summary/$kind')));
final compareProvider = FutureProvider.autoDispose
    .family<Loaded<J>, (String, String)>((ref, k) async => _l(await ref.watch(_api).get('/compare?a=${Uri.encodeComponent(k.$1)}&b=${Uri.encodeComponent(k.$2)}')));
final searchProvider = FutureProvider.autoDispose
    .family<Loaded<J>, String>((ref, q) async => _l(await ref.watch(_api).get('/search?q=${Uri.encodeComponent(q)}')));
final changesProvider = FutureProvider.autoDispose
    .family<Loaded<J>, String>((ref, since) async => _l(await ref.watch(_api).get('/changes?since=${Uri.encodeComponent(since)}')));

// ------------------------------------------------------------------ remote flags with local fallback (all features default ON)
const localFlags = <String, bool>{
  'u_today_card': true, 'u_traffic_lights': true, 'u_simple_mode': true, 'u_explain': true, 'u_tour': true, 'u_widget': true,
  'u_search': true, 'u_favourites': true, 'u_quick_actions': true, 'u_quiet_hours': true, 'u_summary': true, 'u_changes': true,
  'u_compare': true, 'u_journal_notes': true, 'u_export': true, 'u_help': true, 'u_voice': true, 'u_weather': true,
  'k_research_hub': true, 'k_forward_dashboard': true, 'k_readiness': true, 'k_backup_status': true,
  // GGM (Phase 4): read-only screens ON
  'ggm_edge_card': true, 'ggm_perf_strip': true, 'ggm_scorecard': true, 't4_replay': true, 't5_leaderboard': true, 't9_heatmap': true,
  'w8_alerts_page': true, 'm3_crash_reports': true,
};

class Flags extends StateNotifier<Map<String, bool>> {
  Flags(this._api, this._p) : super({...localFlags, ..._cached(_p)}) {
    refresh();
  }
  final Api _api;
  final SharedPreferences _p;
  static Map<String, bool> _cached(SharedPreferences p) {
    final out = <String, bool>{};
    for (final k in localFlags.keys) {
      final v = p.getBool('flag_$k');
      if (v != null) out[k] = v;
    }
    return out;
  }

  Future<void> refresh() async {
    try {
      final r = await _api.get('/flags', timeout: const Duration(seconds: 8));
      final f = (r.data['flags'] as Map?) ?? const {};
      final next = {...state};
      for (final e in f.entries) {
        if (e.value is bool && localFlags.containsKey(e.key)) {
          next['${e.key}'] = e.value as bool;
          await _p.setBool('flag_${e.key}', e.value as bool);
        }
      }
      if (mounted) state = next;
    } catch (_) {}
  }

  bool on(String k) => state[k] ?? localFlags[k] ?? false;
}

final flagsProvider = StateNotifierProvider<Flags, Map<String, bool>>((ref) => Flags(ref.watch(apiProvider), ref.watch(prefsProvider)));
bool flagOn(WidgetRef ref, String k) => ref.watch(flagsProvider)[k] ?? localFlags[k] ?? false;

// ------------------------------------------------------------------ phone-only settings: simple / expert mode, favourites, tour, last open
class UiPrefs extends StateNotifier<({bool expert, List<String> favs, bool tourDone, String lastOpen})> {
  UiPrefs(this._p)
      : super((
          expert: _p.getBool('expert') ?? false,
          favs: _p.getStringList('favs') ?? const [],
          tourDone: _p.getBool('tour_done') ?? false,
          lastOpen: _p.getString('last_open') ?? '',
        ));
  final SharedPreferences _p;

  Future<void> setExpert(bool v) async {
    state = (expert: v, favs: state.favs, tourDone: state.tourDone, lastOpen: state.lastOpen);
    await _p.setBool('expert', v);
  }

  Future<void> toggleFav(String route) async {
    final f = [...state.favs];
    f.contains(route) ? f.remove(route) : f.add(route);
    if (f.length > 6) f.removeAt(0);
    state = (expert: state.expert, favs: f, tourDone: state.tourDone, lastOpen: state.lastOpen);
    await _p.setStringList('favs', f);
  }

  Future<void> finishTour() async {
    state = (expert: state.expert, favs: state.favs, tourDone: true, lastOpen: state.lastOpen);
    await _p.setBool('tour_done', true);
  }

  Future<void> resetTour() async {
    state = (expert: state.expert, favs: state.favs, tourDone: false, lastOpen: state.lastOpen);
    await _p.setBool('tour_done', false);
  }

  /// U16: remembers when the app was last opened (UTC); the "Kya badla?" screen asks the server for changes since then.
  Future<String> markOpened() async {
    final prev = state.lastOpen;
    final now = DateTime.now().toUtc().toIso8601String();
    state = (expert: state.expert, favs: state.favs, tourDone: state.tourDone, lastOpen: now);
    await _p.setString('last_open', now);
    await _p.setString('prev_open', prev);
    return prev;
  }

  String get previousOpen => _p.getString('prev_open') ?? '';
}

final uiPrefsProvider =
    StateNotifierProvider<UiPrefs, ({bool expert, List<String> favs, bool tourDone, String lastOpen})>((ref) => UiPrefs(ref.watch(prefsProvider)));
