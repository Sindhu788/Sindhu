import 'dart:math';

import 'api.dart';

/// Mobile P3 Part B: owner controls. The server allow-list is the real guard; the app only offers the allowed actions.
/// Flow: fresh PIN / biometric re-check (lock_screen.confirmOwner) -> POST /control/session -> short-lived control token (kept in
/// memory only, never stored) -> POST /control/action with X-Control-Token + Idempotency-Key. MAIN is never a target here.
class ControlClient {
  ControlClient(this.api);
  final Api api;

  static String newIdempotencyKey() {
    final r = Random.secure();
    return 'app-${DateTime.now().toUtc().millisecondsSinceEpoch}-${List.generate(12, (_) => r.nextInt(16).toRadixString(16)).join()}';
  }

  static bool isLabWallet(String id) => RegExp(r'^LAB-[1-5]$').hasMatch(id);

  Future<Map<String, dynamic>> run(String action, String target, Map<String, dynamic> reauth, {String? idempotencyKey}) async {
    if ((action == 'lab_pause' || action == 'lab_resume') && !isLabWallet(target)) {
      throw ArgumentError('LAB wallets only');
    }
    final session = await api.post('/control/session', {'reauth': reauth});
    final token = session['control_token'] as String;
    return api.post('/control/action', {'action': action, 'target': target},
        headers: {'X-Control-Token': token, 'Idempotency-Key': idempotencyKey ?? newIdempotencyKey()});
  }
}
