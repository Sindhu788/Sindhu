import 'dart:math';

import 'api.dart';

/// Mobile P3 Part B: owner controls. The server allow-list is the real guard; the app only offers the allowed actions.
/// Flow: fresh PIN / biometric re-check (lock_screen.confirmOwner) -> POST /control/session -> short-lived control token (kept in
/// memory only, never stored) -> POST /control/action with X-Control-Token + Idempotency-Key. MAIN is never a target here.
/// GGM M1 adds: lab_strategy_pause / lab_strategy_resume (target `wallet:strategy`, optional confirm_decay) and lab_custom_create
/// (target = new wallet name, params = {start_balance, strategies, exit_profile}).
class ControlClient {
  ControlClient(this.api);
  final Api api;

  static String newIdempotencyKey() {
    final r = Random.secure();
    return 'app-${DateTime.now().toUtc().millisecondsSinceEpoch}-${List.generate(12, (_) => r.nextInt(16).toRadixString(16)).join()}';
  }

  static bool isLabWallet(String id) => RegExp(r'^LAB-[1-5]$').hasMatch(id);
  static bool isAnyLab(String id) => RegExp(r'^(LAB-[1-5]|LAB-[0-9a-f]{8})$').hasMatch(id);
  static final _sid = RegExp(r'^[A-Za-z0-9_-]{2,40}$');

  Future<Map<String, dynamic>> run(String action, String target, Map<String, dynamic> reauth,
      {String? idempotencyKey, Map<String, dynamic> extra = const {}}) async {
    if ((action == 'lab_pause' || action == 'lab_resume') && !isLabWallet(target)) {
      throw ArgumentError('LAB wallets only');
    }
    if (action == 'lab_strategy_pause' || action == 'lab_strategy_resume') {
      final parts = target.split(':');
      if (parts.length != 2 || !isAnyLab(parts[0]) || !_sid.hasMatch(parts[1])) throw ArgumentError('LAB wallet + strategy only');
    }
    final session = await api.post('/control/session', {'reauth': reauth});
    final token = session['control_token'] as String;
    return api.post('/control/action', {'action': action, 'target': target, ...extra},
        headers: {'X-Control-Token': token, 'Idempotency-Key': idempotencyKey ?? newIdempotencyKey()});
  }

  Future<Map<String, dynamic>> strategy(String walletId, String strategyId,
          {required bool pause, bool confirmDecay = false, required Map<String, dynamic> reauth}) =>
      run(pause ? 'lab_strategy_pause' : 'lab_strategy_resume', '$walletId:$strategyId', reauth, extra: {if (confirmDecay) 'confirm_decay': true});

  Future<Map<String, dynamic>> createCustomLab(String name, double startBalance, List<String> strategies, String exitProfile,
          {required Map<String, dynamic> reauth}) =>
      run('lab_custom_create', name, reauth, extra: {
        'params': {'start_balance': startBalance, 'strategies': strategies, 'exit_profile': exitProfile}
      });
}
