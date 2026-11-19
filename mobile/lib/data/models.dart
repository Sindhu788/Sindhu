import 'dart:convert';

// Typed models for the read-only mobile API v1 (docs/MOBILE_API.md). Hand-written fromJson: tolerant of missing fields and
// int/double mixes, so a new server field never crashes the app. Field names follow the live API (contract-tested).

double? _d(Object? v) => v is num ? v.toDouble() : (v is String ? double.tryParse(v) : null);
int _i(Object? v, [int def = 0]) => v is num ? v.toInt() : (v is String ? int.tryParse(v) ?? def : def);
String _s(Object? v, [String def = '']) => v == null ? def : v.toString();
Map<String, dynamic> _m(Object? v) => v is Map<String, dynamic> ? v : <String, dynamic>{};
List<dynamic> _l(Object? v) => v is List ? v : const [];

class Me {
  Me(this.id, this.name, this.scopes, this.createdAt, this.demo, this.serverCommit);
  final String id, name, createdAt, serverCommit;
  final List<String> scopes;
  final bool demo;
  factory Me.fromJson(Map<String, dynamic> j) {
    final d = _m(j['device']);
    return Me(_s(d['id']), _s(d['name']), _l(d['scopes']).map((e) => e.toString()).toList(), _s(d['created_at']), j['demo'] == true,
        _s(j['server_commit']));
  }
}

class Meta {
  Meta(this.minVersion, this.latestVersion, this.serverCommit, this.maintenance);
  final String minVersion, latestVersion, serverCommit;
  final bool maintenance;
  factory Meta.fromJson(Map<String, dynamic> j) =>
      Meta(_s(j['app_min_version'], '0.0.0'), _s(j['app_latest_version'], '0.0.0'), _s(j['server_commit']), j['maintenance'] == true);
}

/// "1.2.3" < "1.10.0" etc.
bool versionLess(String a, String b) {
  List<int> p(String v) => v.split('.').map((x) => int.tryParse(x) ?? 0).toList()..addAll([0, 0, 0]);
  final x = p(a), y = p(b);
  for (var i = 0; i < 3; i++) {
    if (x[i] != y[i]) return x[i] < y[i];
  }
  return false;
}

class FeedItem {
  FeedItem(this.event, this.text, this.code, this.detail, this.at);
  final String event, text, code, detail, at;
  factory FeedItem.fromJson(Map<String, dynamic> j) => FeedItem(_s(j['event']), _s(j['text']), _s(j['code']), _s(j['detail']), _s(j['at']));
}

class HomeData {
  HomeData({required this.mood, required this.state, required this.sentence, required this.lightColor, required this.idleReason,
      required this.equity, required this.cash, required this.openPositions, required this.dayPnl, required this.epoch,
      required this.lastScan, required this.engineRunning, required this.build, required this.active, required this.shadow,
      required this.paused, required this.feed, required this.asOf, required this.demo, this.regime = ''});
  final String mood, state, sentence, lightColor, idleReason, lastScan, build, asOf, regime;
  final double? equity, cash, dayPnl;
  final int openPositions, epoch, active, shadow, paused;
  final bool? engineRunning;
  final List<FeedItem> feed;
  final bool demo;
  factory HomeData.fromJson(Map<String, dynamic> j) {
    final w = _m(j['wallet']), v = _m(j['vitals']), s = _m(j['strategies']), light = _m(j['light']);
    return HomeData(
      mood: _s(j['mood']), state: _s(j['state']), sentence: _s(j['sentence']), lightColor: _s(light['color'], 'amber'),
      idleReason: _s(j['idle_reason']), equity: _d(w['equity']), cash: _d(w['cash']), openPositions: _i(w['open_positions']),
      dayPnl: _d(w['day_pnl']), epoch: _i(w['epoch']), lastScan: _s(v['last_scan']), engineRunning: v['engine_running'] as bool?,
      build: _s(v['build']), active: _i(s['active']), shadow: _i(s['shadow']), paused: _i(s['paused']),
      feed: _l(j['feed']).map((e) => FeedItem.fromJson(_m(e))).toList(), asOf: _s(j['as_of']), demo: j['demo'] == true,
      regime: j['market_regime'] == j['state'] ? '' : _s(j['market_regime']));
  }
}

class WalletCard {
  WalletCard({required this.id, required this.name, required this.type, required this.label, required this.startBalance,
      required this.equity, required this.cash, required this.pnl, required this.open, required this.closed, required this.state,
      required this.stateReason, required this.status});
  final String id, name, type, label, state, stateReason, status;
  final double? startBalance, equity, cash, pnl;
  final int open, closed;
  factory WalletCard.fromJson(Map<String, dynamic> j) => WalletCard(
      id: _s(j['id']), name: _s(j['name']), type: _s(j['type']), label: _s(j['label']), startBalance: _d(j['start_balance']),
      equity: _d(j['equity']), cash: _d(j['cash']), pnl: _d(j['pnl']), open: _i(j['open_positions']), closed: _i(j['closed_trades']),
      state: _s(j['state']), stateReason: _s(j['state_reason']), status: _s(j['status']));
}

class WalletsData {
  WalletsData(this.main, this.lab, this.note);
  final List<WalletCard> main, lab;
  final String note;
  factory WalletsData.fromJson(Map<String, dynamic> j) => WalletsData(_l(j['main']).map((e) => WalletCard.fromJson(_m(e))).toList(),
      _l(j['lab']).map((e) => WalletCard.fromJson(_m(e))).toList(), _s(j['note']));
}

class Point {
  const Point(this.t, this.v);
  final DateTime t;
  final double v;
}

class Position {
  Position(this.raw);
  final Map<String, dynamic> raw;
  String get symbol => _s(raw['symbol']);
  String get side => _s(raw['side']);
  String get status => _s(raw['status'], raw['closed_at'] != null ? 'closed' : 'open');
  String get strategy => _s(raw['strategy_name'], _s(raw['strategy_id']));
  double? get entry => _d(raw['entry_price'] ?? raw['entry'] ?? raw['price']);
  double? get exit => _d(raw['exit_price'] ?? raw['exit']);
  double? get stop => _d(raw['stop_loss']);
  double? get target => _d(raw['take_profit']);
  double? get pnl => _d(raw['pnl']);
  String get openedAt => _s(raw['opened_at'] ?? raw['created_at']);
  String get closedAt => _s(raw['closed_at']);
  String get reason => _s(raw['close_reason'] ?? raw['exit_reason'] ?? raw['reason']);
  String get timeframe => _s(raw['timeframe']);
  String get validation => _s(raw['validation_class']);
}

class WalletDetail {
  WalletDetail(this.card, this.curve, this.open, this.trades, this.closedTrades, this.winPct, this.pf, this.netPnl, this.maxDdPct, this.whyNot);
  final WalletCard card;
  final List<Point> curve;
  final List<Position> open, trades;
  final int closedTrades;
  final double? winPct, pf, netPnl, maxDdPct;
  final Map<String, int> whyNot;
  factory WalletDetail.fromJson(Map<String, dynamic> j) {
    final st = _m(j['stats']);
    final why = <String, int>{};
    for (final g in _m(j['why_not_taken']).values) {
      _m(g).forEach((k, v) => why[k] = (why[k] ?? 0) + _i(v));
    }
    return WalletDetail(
      WalletCard.fromJson(j),
      _l(j['equity_curve']).map((e) {
        final m = _m(e);
        return Point(DateTime.tryParse(_s(m['t']))?.toUtc() ?? DateTime.fromMillisecondsSinceEpoch(0, isUtc: true), _d(m['equity']) ?? 0);
      }).toList(),
      _l(j['open']).map((e) => Position(_m(e))).toList(),
      _l(j['trades']).map((e) => Position(_m(e))).toList(),
      _i(st['closed_trades']), _d(st['win_pct']), _d(st['profit_factor']), _d(st['net_pnl']), _d(j['max_drawdown_pct']), why,
    );
  }
}

class JournalItem {
  JournalItem(this.raw);
  final Map<String, dynamic> raw;
  String get id => _s(raw['id']);
  String get walletId => _s(raw['wallet_id']);
  String get createdAt => _s(raw['created_at']);
  String get event => _s(raw['event']);
  String get strategy => _s(raw['strategy_name'], _s(raw['strategy_id']));
  String get symbol => _s(raw['symbol']);
  String get timeframe => _s(raw['timeframe']);
  String get side => _s(raw['side']);
  double? get price => _d(raw['price']);
  double? get stop => _d(raw['stop_loss']);
  double? get target => _d(raw['take_profit']);
  String get reason => _s(raw['reason']);

  /// The gates column is a JSON string on the server; shown as simple "name: value" lines.
  List<MapEntry<String, String>> get gates {
    final g = raw['gates'];
    Map<String, dynamic> m = {};
    if (g is Map<String, dynamic>) m = g;
    if (g is String && g.startsWith('{')) {
      try {
        m = Map<String, dynamic>.from(jsonDecode(g) as Map);
      } catch (_) {}
    }
    return m.entries.map((e) => MapEntry(e.key.replaceAll('_', ' '), e.value.toString())).toList();
  }
}

class Page<T> {
  Page(this.items, this.page, this.total, this.hasMore);
  final List<T> items;
  final int page, total;
  final bool hasMore;
  static Page<T> fromJson<T>(Map<String, dynamic> j, T Function(Map<String, dynamic>) f) =>
      Page(_l(j['items']).map((e) => f(_m(e))).toList(), _i(j['page'], 1), _i(j['total']), j['has_more'] == true);
}

class StrategyRow {
  StrategyRow(this.name, this.code, this.title, this.verdict, this.eligible, this.lockboxAttempts);
  final String name, code, title, verdict;
  final bool eligible;
  final int lockboxAttempts;
  factory StrategyRow.fromJson(Map<String, dynamic> j) =>
      StrategyRow(_s(j['name']), _s(j['code']), _s(j['title']), _s(j['verdict'], 'NOT RUN'), j['wallet_eligible'] == true, _i(j['lockbox_attempts']));
}

class StrategyGroup {
  StrategyGroup(this.status, this.strategies);
  final String status;
  final List<StrategyRow> strategies;
  Map<String, int> get verdictCounts {
    final m = <String, int>{};
    for (final s in strategies) {
      m[s.verdict] = (m[s.verdict] ?? 0) + 1;
    }
    return m;
  }
}

class RankedStrategy {
  RankedStrategy(this.short, this.name, this.pf, this.trades, this.verdict);
  final String short, name, verdict;
  final double? pf;
  final int trades;
  factory RankedStrategy.fromJson(Map<String, dynamic> j) =>
      RankedStrategy(_s(j['short']), _s(j['name']), _d(j['pf']), _i(j['trades']), _s(j['verdict']));
}

class ResultsData {
  ResultsData(this.groups, this.verdictCounts, this.whyCash, this.top, this.bottom, this.nameToCode, this.sources);
  final List<StrategyGroup> groups;
  final Map<String, int> verdictCounts;
  final List<String> whyCash, sources;
  final List<RankedStrategy> top, bottom;
  final Map<String, String> nameToCode;
  factory ResultsData.fromJson(Map<String, dynamic> j) {
    final sum = _m(j['summary']);
    return ResultsData(
      _l(j['groups']).map((g) => StrategyGroup(_s(_m(g)['status']), _l(_m(g)['strategies']).map((e) => StrategyRow.fromJson(_m(e))).toList())).toList(),
      _m(j['verdict_counts']).map((k, v) => MapEntry(k, _i(v))),
      _l(j['why_main_in_cash']).map((e) => e.toString()).toList(),
      _l(sum['top']).map((e) => RankedStrategy.fromJson(_m(e))).toList(),
      _l(sum['bottom']).map((e) => RankedStrategy.fromJson(_m(e))).toList(),
      _m(j['name_to_code']).map((k, v) => MapEntry(k, v.toString())),
      _l(j['sources']).map((e) => e.toString()).toList(),
    );
  }
}

class LabSeries {
  LabSeries(this.days, this.equity, this.drawdown, this.inMarket);
  final List<DateTime> days;
  final List<double> equity, drawdown, inMarket;
  factory LabSeries.fromJson(Map<String, dynamic> j) => LabSeries(
      _l(j['days']).map((e) => DateTime.parse('${e}T00:00:00Z')).toList(),
      _l(j['equity']).map((e) => _d(e) ?? 0).toList(),
      _l(j['drawdown_pct']).map((e) => _d(e) ?? 0).toList(),
      _l(j['in_market_pct']).map((e) => _d(e) ?? 0).toList());
  List<Point> points(List<double> v) => [for (var i = 0; i < days.length && i < v.length; i++) Point(days[i], v[i])];
}

class Criterion {
  Criterion(this.name, this.pass, this.detail);
  final String name, detail;
  final bool pass;
}

class LabData {
  LabData(this.accounts, this.daysRecorded, this.decisionDate, this.backfilled, this.verdict, this.criteria, this.note);
  final Map<String, LabSeries> accounts;
  final int daysRecorded;
  final String decisionDate, verdict, note;
  final List<String> backfilled;
  final List<Criterion> criteria;
  factory LabData.fromJson(Map<String, dynamic> j) {
    final p13 = _m(j['p13']);
    return LabData(
      _m(j['accounts']).map((k, v) => MapEntry(k, LabSeries.fromJson(_m(v)))),
      _i(j['days_recorded']), _s(j['decision_date'], '2027-02-15'),
      _l(j['backfilled_days']).map((e) => e.toString()).toList(), _s(p13['verdict']),
      _l(p13['criteria']).map((e) => Criterion(_s(_m(e)['name']), _m(e)['pass'] == true, _s(_m(e)['detail']))).toList(),
      _s(p13['note']),
    );
  }
  int daysLeft(DateTime now) => DateTime.parse('${decisionDate}T00:00:00Z').difference(DateTime.utc(now.year, now.month, now.day)).inDays;
}

class SchoolUnit {
  SchoolUnit(this.raw);
  final Map<String, dynamic> raw;
  String get unit => _s(raw['unit']);
  String get concept => _s(raw['concept']);
  String get tf => _s(raw['tf']);
  String get status => _s(raw['status']);
  String get statusHelp => _s(raw['status_help']);
  Map<String, dynamic> get design => _m(raw['design']);
  String get verdict => _s(design['verdict'], status);
  Map<String, dynamic> get metrics => _m(design['metrics']);
  int get trades => _i(metrics['trades']);
  double? get winPct => _d(metrics['win_pct']);
  double? get pf => _d(metrics['profit_factor']);
  double? get expectancy => _d(metrics['expectancy_r']);
  double? get randomPercentile => _d(_m(design['random'])['percentile']);
  String get why => _s(design['why']);
}

class SchoolData {
  SchoolData(this.units, this.ladder, this.todayConcept, this.todayWhat, this.todayHow);
  final List<SchoolUnit> units;
  final List<MapEntry<String, int>> ladder;
  final String todayConcept, todayWhat, todayHow;
  factory SchoolData.fromJson(Map<String, dynamic> j) {
    final o = _m(j['overview']);
    final cards = _l(_m(j['cards'])['cards']);
    final units = (cards.isNotEmpty ? cards : _l(o['units'])).map((e) => SchoolUnit(_m(e))).toList();
    final t = _m(o['today_lesson']);
    final lesson = _m(t['lesson']);
    return SchoolData(units, _l(o['ladder']).map((e) => MapEntry(_s(_m(e)['status']), _i(_m(e)['count']))).toList(), _s(t['concept']),
        _s(lesson['what']), _s(lesson['how']));
  }
}

class CheckResult {
  CheckResult(this.code, this.title, this.ok, this.detail);
  final String code, title, detail;
  final bool ok;
}

class HealthData {
  HealthData(this.heartbeat, this.tracker, this.backupText, this.freshCandle, this.commit, this.cronText, this.cronOk, this.openAlerts,
      this.checks, this.backfilled, this.nowText);
  final String heartbeat, tracker, backupText, freshCandle, commit, cronText, nowText;
  final bool? cronOk;
  final int openAlerts;
  final List<CheckResult> checks;
  final List<String> backfilled;
  factory HealthData.fromJson(Map<String, dynamic> j) {
    final cron = _m(j['cron']);
    return HealthData(
      _s(j['last_heartbeat_text']), _s(j['last_tracker_record']), _s(_m(j['last_backup'])['text']), _s(j['last_fresh_candle']),
      _s(j['deploy_commit']), _s(cron['text']), cron['configured'] == true ? cron['ok'] == true : null, _l(j['open_alerts']).length,
      _l(_m(j['last_check'])['results']).map((e) => CheckResult(_s(_m(e)['code']), _s(_m(e)['title']), _m(e)['ok'] == true, _s(_m(e)['detail']))).toList(),
      _l(j['backfilled_days']).map((e) => e.toString()).toList(), _s(j['now_text']),
    );
  }
}

class AlertItem {
  AlertItem(this.code, this.title, this.detail, this.open, this.openedText, this.resolvedText, this.reminders);
  final String code, title, detail, openedText, resolvedText;
  final bool open;
  final int reminders;
  factory AlertItem.fromJson(Map<String, dynamic> j) => AlertItem(_s(j['code']), _s(j['title']), _s(j['detail']), j['open'] == true,
      _s(j['opened_text']), _s(j['resolved_text']), _i(j['reminders']));
}

class Candle {
  const Candle(this.t, this.o, this.h, this.l, this.c);
  final DateTime t;
  final double o, h, l, c;
  factory Candle.fromJson(Map<String, dynamic> j) =>
      Candle(DateTime.fromMillisecondsSinceEpoch(_i(j['t']), isUtc: true), _d(j['o']) ?? 0, _d(j['h']) ?? 0, _d(j['l']) ?? 0, _d(j['c']) ?? 0);
}

// ------------------------------------------------------------------ Mobile P3: five backtest-bucket LAB wallets (research only)
class LabWalletCard {
  LabWalletCard({required this.id, required this.name, required this.rule, required this.members, required this.equity,
      required this.pnl, required this.pnlPct, required this.status, required this.statusText, required this.open, required this.closed});
  final String id, name, rule, status, statusText;
  final int members, open, closed;
  final double? equity, pnl, pnlPct;
  bool get empty => status == 'empty';
  bool get paused => status == 'paused';
  factory LabWalletCard.fromJson(Map<String, dynamic> j) => LabWalletCard(
      id: _s(j['id']), name: _s(j['name']), rule: _s(j['rule']), members: _i(j['members']), equity: _d(j['equity']), pnl: _d(j['pnl']),
      pnlPct: _d(j['pnl_pct']), status: _s(j['status'], 'empty'), statusText: _s(j['status_text']), open: _i(j['open_positions']),
      closed: _i(j['closed_trades']));
}

class LabOverview {
  LabOverview(this.disclaimer, this.snapshotId, this.computedAt, this.wallets, this.overlap, this.ineligible, this.demo);
  final String disclaimer, snapshotId, computedAt;
  final List<LabWalletCard> wallets;
  final List<String> overlap;
  final int ineligible;
  final bool demo;
  factory LabOverview.fromJson(Map<String, dynamic> j) {
    final s = _m(j['snapshot']);
    return LabOverview(_s(j['disclaimer']), _s(s['snapshot_id']), _s(s['computed_at']),
        _l(j['wallets']).map((e) => LabWalletCard.fromJson(_m(e))).toList(),
        _l(j['in_more_than_one']).map((e) => _s(_m(e)['strategy_id'])).toList(), _l(j['ineligible']).length, j['demo'] == true);
  }
}

class LabMember {
  LabMember(this.id, this.name, this.winPct, this.trades, this.netR, this.verdict, this.signal, this.equity, this.paperTrades, this.paperPnl);
  final String id, name, verdict, signal;
  final double? winPct, netR, equity, paperPnl;
  final int trades, paperTrades;
  factory LabMember.fromJson(Map<String, dynamic> j) => LabMember(_s(j['strategy_id']), _s(j['name'], _s(j['strategy_id'])),
      _d(j['backtest_win_pct']), _i(j['backtest_trades']), _d(j['backtest_net_r']), _s(j['verdict']), _s(j['signal_status']),
      _d(j['equity']), _i(j['paper_trades']), _d(j['paper_pnl']));
}

class LabWalletDetail {
  LabWalletDetail(this.card, this.disclaimer, this.members, this.open);
  final LabWalletCard card;
  final String disclaimer;
  final List<LabMember> members;
  final List<Position> open;
  factory LabWalletDetail.fromJson(Map<String, dynamic> j) => LabWalletDetail(LabWalletCard.fromJson(j), _s(j['disclaimer']),
      _l(j['members_list']).map((e) => LabMember.fromJson(_m(e))).toList(), _l(j['open']).map((e) => Position(_m(e))).toList());
}

class LabEquity {
  LabEquity(this.points, this.startCash);
  final List<Point> points;
  final double startCash;
  factory LabEquity.fromJson(Map<String, dynamic> j) {
    final pts = <Point>[];
    for (final e in _l(j['points'])) {
      final m = _m(e), t = DateTime.tryParse(_s(m['at'])), v = _d(m['equity']);
      if (t != null && v != null) pts.add(Point(t.toUtc(), v));
    }
    return LabEquity(pts, _d(j['start_cash']) ?? 0);
  }
}

// ------------------------------------------------------------------ Mobile P3 Part E: update check
class AppVersionInfo {
  AppVersionInfo(this.latest, this.minSupported, this.notes, this.publishedAt);
  final String latest, minSupported, notes, publishedAt;
  factory AppVersionInfo.fromJson(Map<String, dynamic> j) => AppVersionInfo(_s(j['latest_version'], '0.0.0'),
      _s(j['min_supported_version'], '0.0.0'), _s(j['release_notes']), _s(j['published_at']));
  Map<String, dynamic> toJson() => {'latest_version': latest, 'min_supported_version': minSupported, 'release_notes': notes, 'published_at': publishedAt};
  bool updateAvailable(String current) => versionLess(current, latest);
  bool mustUpdate(String current) => versionLess(current, minSupported);
}
