import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import '../data/models.dart';
import 'api.dart';
import 'config.dart';

/// Mobile P3 Part E: update check. Asks /app_version at most once every 6 hours (or when the owner taps "Check for updates").
/// Never downloads or installs anything: it only shows a banner, or a full "update needed" screen when this app is older than
/// the server's min_supported_version.
class UpdateCheck {
  UpdateCheck(this.api, this.prefs, {DateTime Function()? clock}) : _clock = clock ?? (() => DateTime.now().toUtc());
  final Api api;
  final SharedPreferences prefs;
  final DateTime Function() _clock;
  static const every = Duration(hours: 6);

  AppVersionInfo? cached() {
    final s = prefs.getString('update_json');
    if (s == null) return null;
    try {
      return AppVersionInfo.fromJson(jsonDecode(s) as Map<String, dynamic>);
    } catch (_) {
      return null;
    }
  }

  DateTime? lastChecked() => DateTime.tryParse(prefs.getString('update_checked_at') ?? '');

  bool due() {
    final last = lastChecked();
    return last == null || _clock().difference(last) >= every;
  }

  Future<AppVersionInfo?> check({bool force = false}) async {
    if (!force && !due()) return cached();
    try {
      final d = (await api.get('/app_version', auth: false, timeout: const Duration(seconds: 8))).data;
      final info = AppVersionInfo.fromJson(d);
      await prefs.setString('update_json', jsonEncode(info.toJson()));
      await prefs.setString('update_checked_at', _clock().toIso8601String());
      return info;
    } catch (_) {
      return cached();
    }
  }

  static bool available(AppVersionInfo? i) => i != null && i.updateAvailable(AppConfig.appVersion);
  static bool mustUpdate(AppVersionInfo? i) => i != null && i.mustUpdate(AppConfig.appVersion);
}
