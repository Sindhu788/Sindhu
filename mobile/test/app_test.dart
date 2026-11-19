import 'package:flutter_test/flutter_test.dart';
import 'package:sindhu/core/api.dart';
import 'package:sindhu/l10n/strings.dart';

void main() {
  test('every string has English and Hinglish', () {
    const en = S(Lang.en);
    const hi = S(Lang.hi);
    for (final k in ['pairTitle', 'pairHelp', 'waking', 'connected', 'paperOnly', 'pairWrong', 'offline', 'unpair']) {
      expect(en.t(k), isNot(k));
      expect(hi.t(k), isNot(k));
    }
    expect(hi.t('waking'), contains('jaag'));
  });

  test('cold start errors are retried, auth errors are not', () {
    expect(ApiError('network').coldStart, isTrue);
    expect(ApiError('x', 503).coldStart, isTrue);
    expect(ApiError('unauthorized', 401).coldStart, isFalse);
  });
}
