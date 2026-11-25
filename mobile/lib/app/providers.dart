import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../core/api.dart';
import '../core/cache.dart';
import '../core/control.dart';
import '../core/startup.dart';
import '../core/update_check.dart';
import '../data/models.dart';
import '../data/repository.dart';

/// Overridden in main() (Hive cache) and in tests (memory cache, fake token store).
final cacheProvider = Provider<ApiCache>((ref) => MemoryApiCache());
final tokenStoreProvider = Provider<TokenStore>((ref) => SecureTokenStore());
final prefsProvider = Provider<SharedPreferences>((ref) => throw UnimplementedError('prefs override missing'));

/// Increments when the server says this phone is no longer paired: the router sends the user to /pair.
final unpairedTickProvider = StateProvider<int>((ref) => 0);

final apiProvider = Provider<Api>((ref) {
  final api = Api(ref.watch(tokenStoreProvider), ref.watch(cacheProvider));
  api.onUnpaired = () => ref.read(unpairedTickProvider.notifier).state++;
  return api;
});
/// Background server ping started by the splash (P5-CI); the pairing screen shows a calm "server waking up / offline" line from it.
final serverStatusProvider = StateNotifierProvider<ServerStatus, ServerState>((ref) => ServerStatus(ref.watch(apiProvider)));
final repoProvider = Provider<Repo>((ref) => Repo(ref.watch(apiProvider)));

// ------------------------------------------------------------------ app-only preferences (remembered on the phone)
class Prefs extends StateNotifier<({Locale locale, ThemeMode theme, bool secure})> {
  Prefs(this._p)
      : super((
          locale: _p.getString('lang') == 'hi' ? const Locale('en', 'IN') : const Locale('en'),
          theme: switch (_p.getString('theme')) { 'light' => ThemeMode.light, 'system' => ThemeMode.system, _ => ThemeMode.dark },
          secure: _p.getBool('secure') ?? false,
        ));
  final SharedPreferences _p;
  static const _channel = MethodChannel('sindhu/secure');

  bool get hinglish => state.locale.countryCode == 'IN';

  Future<void> setHinglish(bool on) async {
    state = (locale: on ? const Locale('en', 'IN') : const Locale('en'), theme: state.theme, secure: state.secure);
    await _p.setString('lang', on ? 'hi' : 'en');
  }

  Future<void> setTheme(ThemeMode m) async {
    state = (locale: state.locale, theme: m, secure: state.secure);
    await _p.setString('theme', switch (m) { ThemeMode.light => 'light', ThemeMode.system => 'system', _ => 'dark' });
  }

  Future<void> setSecure(bool on) async {
    state = (locale: state.locale, theme: state.theme, secure: on);
    await _p.setBool('secure', on);
    await applySecure();
  }

  /// FLAG_SECURE via a tiny platform channel (MainActivity.kt). Default OFF so the owner can take book screenshots.
  Future<void> applySecure() async {
    try {
      await _channel.invokeMethod<void>('setSecure', state.secure);
    } catch (_) {}
  }
}

final prefsStateProvider = StateNotifierProvider<Prefs, ({Locale locale, ThemeMode theme, bool secure})>((ref) => Prefs(ref.watch(prefsProvider)));

// ------------------------------------------------------------------ screen data (autoDispose: refreshed when a screen opens again)
final meProvider = FutureProvider.autoDispose<Loaded<Me>>((ref) => ref.watch(repoProvider).me());
final homeProvider = FutureProvider.autoDispose<Loaded<HomeData>>((ref) => ref.watch(repoProvider).home());
final walletsProvider = FutureProvider.autoDispose<Loaded<WalletsData>>((ref) => ref.watch(repoProvider).wallets());
final walletProvider = FutureProvider.autoDispose.family<Loaded<WalletDetail>, String>((ref, id) => ref.watch(repoProvider).wallet(id));
final resultsProvider = FutureProvider.autoDispose<Loaded<ResultsData>>((ref) => ref.watch(repoProvider).results());
final labProvider = FutureProvider.autoDispose<Loaded<LabData>>((ref) => ref.watch(repoProvider).lab());
final schoolProvider = FutureProvider.autoDispose<Loaded<SchoolData>>((ref) => ref.watch(repoProvider).school());
final healthProvider = FutureProvider.autoDispose<Loaded<HealthData>>((ref) => ref.watch(repoProvider).health());
final alertsProvider = FutureProvider.autoDispose<Loaded<List<AlertItem>>>((ref) => ref.watch(repoProvider).alerts());
final candlesProvider =
    FutureProvider.autoDispose.family<Loaded<List<Candle>>, (String, String)>((ref, k) => ref.watch(repoProvider).candles(k.$1, k.$2));

// ------------------------------------------------------------------ Mobile P3: LAB wallets, owner controls, update check
final labWalletsProvider = FutureProvider.autoDispose<Loaded<LabOverview>>((ref) => ref.watch(repoProvider).labWallets());
final labWalletProvider = FutureProvider.autoDispose.family<Loaded<LabWalletDetail>, String>((ref, id) => ref.watch(repoProvider).labWallet(id));
final labEquityProvider = FutureProvider.autoDispose.family<Loaded<LabEquity>, String>((ref, id) => ref.watch(repoProvider).labEquity(id));
final controlProvider = Provider<ControlClient>((ref) => ControlClient(ref.watch(apiProvider)));
final updateCheckProvider = Provider<UpdateCheck>((ref) => UpdateCheck(ref.watch(apiProvider), ref.watch(prefsProvider)));

/// Latest known update info: the cached answer at once, then (at most every 6 h) a fresh one from /app_version.
class UpdateNotifier extends StateNotifier<AppVersionInfo?> {
  UpdateNotifier(this.check) : super(check.cached()) {
    refresh();
  }
  final UpdateCheck check;
  Future<AppVersionInfo?> refresh({bool force = false}) async {
    final i = await check.check(force: force);
    if (mounted) state = i;
    return i;
  }
}

final updateProvider = StateNotifierProvider<UpdateNotifier, AppVersionInfo?>((ref) => UpdateNotifier(ref.watch(updateCheckProvider)));
