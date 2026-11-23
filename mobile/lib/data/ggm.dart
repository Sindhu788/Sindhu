import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../app/providers.dart';
import '../core/api.dart';
import 'grand.dart';

/// GGM (Phase 4) screens read /api/mobile/v1/ggm/* through the tolerant [J] wrapper (missing fields show "--", never a crash).
/// MAIN, LAB and the forward test always come back as separate rows; every money number is after fees. PAPER ONLY.
Loaded<J> _l(Loaded<Map<String, dynamic>> x) => x.map(J.of);
AutoDisposeFutureProvider<Loaded<J>> _p(String path) => FutureProvider.autoDispose<Loaded<J>>((ref) async => _l(await ref.watch(apiProvider).get(path)));

final ggmEdgeProvider = _p('/ggm/edge');
final ggmPerfProvider = _p('/ggm/performance');
final ggmScorecardProvider = _p('/ggm/scorecard');
final ggmLeaderboardProvider = _p('/ggm/leaderboard');
final ggmHeatmapProvider = _p('/ggm/heatmap');
final ggmAlertsProvider = _p('/ggm/alerts');
final ggmLabProvider = _p('/ggm/lab');
final ggmLabStrategiesProvider = _p('/ggm/lab-strategies');
final ggmDevicesProvider = _p('/devices');
final ggmLabDetailProvider =
    FutureProvider.autoDispose.family<Loaded<J>, String>((ref, id) async => _l(await ref.watch(apiProvider).get('/ggm/lab/${Uri.encodeComponent(id)}')));
final ggmReplayProvider =
    FutureProvider.autoDispose.family<Loaded<J>, String>((ref, id) async => _l(await ref.watch(apiProvider).get('/ggm/replay/${Uri.encodeComponent(id)}')));

/// Fewer than this many trades in a period -> "Data kam hai" (the server sends `few` too; this is only the fallback).
const fewTrades = 30;

/// Client-side copy of the server's custom LAB rules (paper_trading/lab_web.validate_create). The server stays the real guard.
String? labNameProblem(String name) {
  if (name.length < 3 || name.length > 40) return 'length';
  if (!RegExp(r'^[A-Za-z0-9][A-Za-z0-9_-]{2,39}$').hasMatch(name)) return 'chars';
  if (RegExp(r'^(MAIN|MAIN_WALLET|MAIN-WALLET|LAB-[1-5])$', caseSensitive: false).hasMatch(name)) return 'reserved';
  return null;
}

bool labBalanceOk(double? v) => v != null && v >= 10 && v <= 10000;

/// Custom LAB ids look like LAB-1a2b3c4d; research groups are LAB-1..LAB-5.
bool isAnyLabWallet(String id) => RegExp(r'^(LAB-[1-5]|LAB-[0-9a-f]{8})$').hasMatch(id);
