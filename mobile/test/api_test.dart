import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/core/cache.dart';
import 'package:sindhu/core/errors.dart';

import 'support.dart';

void main() {
  test('sends the bearer token and caches with ETag; 304 serves the cached copy', () async {
    final cache = MemoryApiCache();
    final a = FakeAdapter();
    final api = fakeApi(a, cache: cache);
    final first = await api.get('/home');
    expect(first.fromCache, isFalse);
    expect(a.requests.last.headers['Authorization'], 'Bearer access-test');
    a.handler = (o) => o.headers['If-None-Match'] == '"home.json"' ? const Reply(304, '') : null;
    final second = await api.get('/home');
    expect(second.fromCache, isTrue);
    expect(second.offline, isFalse);
    expect(second.data['state'], first.data['state']);
  });

  test('offline: cached copy is returned and marked offline', () async {
    final cache = MemoryApiCache();
    final a = FakeAdapter();
    final api = fakeApi(a, cache: cache);
    await api.get('/wallets');
    a.network = false;
    final r = await api.get('/wallets');
    expect(r.offline, isTrue);
    expect(r.stale, isTrue);
    expect(r.data['count'], 1);
  });

  test('offline and nothing cached -> network error', () async {
    final api = fakeApi(FakeAdapter(network: false));
    expect(() => api.get('/home'), throwsA(isA<AppError>().having((e) => e.kind, 'kind', ErrorKind.network)));
  });

  test('401 -> refresh once -> retried with the new token', () async {
    final tokens = FakeTokens(a: 'old');
    final a = FakeAdapter();
    a.handler = (o) {
      if (o.uri.path.endsWith('/token/refresh')) {
        return Reply.ok({'access_token': 'new', 'refresh_token': 'r2', 'issued_at': 'x'});
      }
      if (o.headers['Authorization'] == 'Bearer old') return Reply.err(401, 'unauthorized');
      return null;
    };
    final api = fakeApi(a, tokens: tokens);
    final r = await api.get('/me');
    expect(r.data['device'], isNotNull);
    expect(tokens.a, 'new');
  });

  test('refresh fails -> onUnpaired fires and auth error is thrown', () async {
    var unpaired = 0;
    final a = FakeAdapter(handler: (o) => Reply.err(401, o.uri.path.endsWith('/token/refresh') ? 'invalid_refresh' : 'unauthorized'));
    final api = fakeApi(a)..onUnpaired = () => unpaired++;
    await expectLater(api.get('/me'), throwsA(isA<AppError>().having((e) => e.kind, 'kind', ErrorKind.auth)));
    expect(unpaired, 1);
  });

  test('retry interceptor: 503 then 200 (Render waking up)', () async {
    var n = 0;
    final a = FakeAdapter(handler: (o) => (n++ < 2) ? Reply.err(503, 'unavailable') : null);
    final r = await fakeApi(a).get('/home');
    expect(r.data['state'], isNotEmpty);
    expect(n, 3);
  });

  test('warming answer without cache -> warming error (friendly message, auto retry later)', () async {
    final a = FakeAdapter(handler: (o) => Reply.ok({'warming': true, 'retry_after_s': 30}));
    expect(() => fakeApi(a).get('/school'), throwsA(isA<AppError>().having((e) => e.kind, 'kind', ErrorKind.warming)));
  });

  test('pairing saves tokens; wrong code maps to an error', () async {
    final tokens = FakeTokens(a: null, r: null);
    final ok = FakeAdapter(handler: (o) => Reply.ok({'access_token': 'A', 'refresh_token': 'R', 'issued_at': 'now'}));
    await fakeApi(ok, tokens: tokens).pair('123456', 'phone');
    expect(tokens.a, 'A');
    final bad = FakeAdapter(handler: (o) => Reply.err(401, 'invalid_code'));
    expect(() => fakeApi(bad).pair('000000', 'x'), throwsA(isA<AppError>()));
  });
}
