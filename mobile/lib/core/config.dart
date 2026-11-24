/// Environments. Build with --dart-define=SINDHU_ENV=local for a laptop server (debug builds only; release is HTTPS-only).
class AppConfig {
  static const env = String.fromEnvironment('SINDHU_ENV', defaultValue: 'prod');
  static const appVersion = '1.2.1';
  static const buildNumber = 6;
  static String get baseUrl => env == 'local' ? 'http://10.0.2.2:8000' : 'https://sindhu-cloud-1.onrender.com';
  static const apiPrefix = '/api/mobile/v1';
  static const privacyUrl = 'https://sindhu-cloud-1.onrender.com/privacy';
  static const coldStartMaxSeconds = 90;
  static const decisionDate = '2027-02-15';

  /// Mobile P3 Part D: push notifications need the owner's Firebase project (docs/OWNER_TODO.md). OFF until then; the app is
  /// complete without it. Turned on only by a build with --dart-define=SINDHU_PUSH=on after Firebase is set up.
  static const pushEnabled = String.fromEnvironment('SINDHU_PUSH', defaultValue: 'off') == 'on';
}
