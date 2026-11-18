/// Environments. Build with --dart-define=SINDHU_ENV=local to use a laptop server (Android emulator reaches the host at 10.0.2.2).
class AppConfig {
  static const env = String.fromEnvironment('SINDHU_ENV', defaultValue: 'prod');
  static const appVersion = '0.1.0';
  static String get baseUrl => env == 'local' ? 'http://10.0.2.2:8000' : 'https://sindhu-cloud-1.onrender.com';
  static const apiPrefix = '/api/mobile/v1';
  static const coldStartMaxSeconds = 90;
}
