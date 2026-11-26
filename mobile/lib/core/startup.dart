import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'api.dart';
import 'config.dart';
import 'errors.dart';

/// Startup budget (P5-CI). Nothing that runs at start may block the owner for long:
///  - every network call made at start gives up after [networkTimeout] (8 s),
///  - the splash screen ends after at most [splashMax] (3 s), whatever the server or the phone storage is doing,
///  - reading the phone's secure storage gives up after [storageTimeout] (2 s).
class StartupLimits {
  static const networkTimeout = Duration(seconds: 8);
  static const storageTimeout = Duration(seconds: 2);
  static const splashMax = Duration(seconds: 3);
}

/// Runs [task]; when it throws or takes longer than [limit], answers [fallback] instead of waiting.
Future<T> withDeadline<T>(Future<T> Function() task, Duration limit, T fallback) async {
  try {
    return await task().timeout(limit);
  } catch (_) {
    return fallback;
  }
}

/// The phone's token store answered too slowly for the splash, but it may still answer (a cold secure storage on a slow phone can take several seconds).
/// True when [pending] finally yields a token within [limit]; false when it yields none, throws, or stays silent. Never throws.
Future<bool> lateTokenAnswer(Future<String?> pending, {Duration limit = const Duration(seconds: 90)}) =>
    withDeadline<bool>(() async => (await pending) != null, limit, false);

enum StartTarget { home, pair }

/// Where the splash goes. [paired] is true / false when the token store answered in time and null when it did not
/// (then the calm pairing screen opens: nothing is deleted, the next start tries again).
StartTarget decideTarget({required bool? paired}) => paired == true ? StartTarget.home : StartTarget.pair;

/// What we know about the server right now. Shown calmly (never a raw error) on the pairing screen.
enum ServerState { unknown, awake, waking, offline }

class ServerStatus extends StateNotifier<ServerState> {
  ServerStatus(this._api, {this.step = const Duration(seconds: 5), this.maxSeconds = AppConfig.coldStartMaxSeconds, this.timeout = StartupLimits.networkTimeout})
      : super(ServerState.unknown);
  final Api _api;
  final Duration step, timeout;
  final int maxSeconds;
  Timer? _timer;
  bool _running = false;
  final _sw = Stopwatch();

  /// Pings /meta in the background (each try at most [timeout]) until the server answers, for about [maxSeconds].
  /// Never blocks the UI and never throws.
  void start() {
    if (_running) return;
    _running = true;
    _sw
      ..reset()
      ..start();
    _try();
  }

  Future<void> _try() async {
    try {
      await _api.ping(timeout: timeout);
      _set(ServerState.awake);
      _running = false;
      return;
    } on AppError catch (e) {
      if (!e.retryable) {
        _set(ServerState.awake); // the server answered (just not with data): it is up
        _running = false;
        return;
      }
    } catch (_) {
      // fall through: treated like a network problem
    }
    if (!mounted) return;
    if (_sw.elapsed.inSeconds >= maxSeconds) {
      _set(ServerState.offline);
      _running = false;
      return;
    }
    _set(ServerState.waking);
    _timer = Timer(step, _try);
  }

  void _set(ServerState s) {
    if (mounted) state = s;
  }

  /// Owner pressed "try again".
  void retry() {
    _timer?.cancel();
    _running = false;
    start();
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }
}
