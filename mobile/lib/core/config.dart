/// Environments. Build with --dart-define=SINDHU_ENV=local for a laptop server (debug builds only; release is HTTPS-only).
class AppConfig {
  static const env = String.fromEnvironment('SINDHU_ENV', defaultValue: 'prod');
  static const appVersion = '0.2.0';
  static const buildNumber = 2;
  static String get baseUrl => env == 'local' ? 'http://10.0.2.2:8000' : 'https://sindhu-cloud-1.onrender.com';
  static const apiPrefix = '/api/mobile/v1';
  static const privacyUrl = 'https://sindhu-cloud-1.onrender.com/privacy';
  static const coldStartMaxSeconds = 90;
  static const decisionDate = '2027-02-15';
}
