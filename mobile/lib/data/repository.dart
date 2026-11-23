import '../core/api.dart';
import 'models.dart';

/// One place that turns API paths into typed models. Every call goes through the offline cache in [Api.get].
class Repo {
  Repo(this.api);
  final Api api;

  Future<Loaded<T>> _get<T>(String path, T Function(Map<String, dynamic>) f) async => (await api.get(path)).map(f);

  Future<Loaded<Me>> me() => _get('/me', Me.fromJson);
  Future<Loaded<HomeData>> home() => _get('/home', HomeData.fromJson);
  Future<Loaded<WalletsData>> wallets() => _get('/wallets', WalletsData.fromJson);
  Future<Loaded<WalletDetail>> wallet(String id) => _get('/wallets/${Uri.encodeComponent(id)}', WalletDetail.fromJson);
  Future<Loaded<Page<Position>>> positions(String status, int page) =>
      _get('/positions?status=$status&page=$page', (j) => Page.fromJson(j, Position.new));
  Future<Loaded<Page<JournalItem>>> journal(int page, {String wallet = '', String event = '', String day = ''}) {
    final q = StringBuffer('/journal?page=$page');
    if (wallet.isNotEmpty) q.write('&wallet=${Uri.encodeComponent(wallet)}');
    if (event.isNotEmpty) q.write('&event=${Uri.encodeComponent(event)}');
    if (day.isNotEmpty) q.write('&day=$day');
    return _get(q.toString(), (j) => Page.fromJson(j, JournalItem.new));
  }

  Future<Loaded<ResultsData>> results() => _get('/results', ResultsData.fromJson);
  Future<Loaded<LabData>> lab() => _get('/portfolio-lab', LabData.fromJson);
  Future<Loaded<SchoolData>> school() => _get('/school', SchoolData.fromJson);
  Future<Loaded<HealthData>> health() => _get('/system/health', HealthData.fromJson);
  Future<Loaded<List<AlertItem>>> alerts() =>
      _get('/alerts', (j) => ((j['items'] as List?) ?? const []).map((e) => AlertItem.fromJson(e as Map<String, dynamic>)).toList());
  // Mobile P3: five backtest-bucket LAB wallets (research only)
  Future<Loaded<LabOverview>> labWallets() => _get('/lab/wallets', LabOverview.fromJson);
  Future<Loaded<LabWalletDetail>> labWallet(String id) => _get('/lab/wallets/${Uri.encodeComponent(id)}', LabWalletDetail.fromJson);
  Future<Loaded<Page<Position>>> labTrades(String id, int page) =>
      _get('/lab/wallets/${Uri.encodeComponent(id)}/trades?page=$page', (j) => Page.fromJson(j, Position.new));
  Future<Loaded<LabEquity>> labEquity(String id) => _get('/lab/wallets/${Uri.encodeComponent(id)}/equity', LabEquity.fromJson);

  Future<Loaded<List<Candle>>> candles(String symbol, String tf) => _get('/candles?symbol=$symbol&tf=$tf&limit=120',
      (j) => ((j['candles'] as List?) ?? const []).map((e) => Candle.fromJson(e as Map<String, dynamic>)).toList());
}
