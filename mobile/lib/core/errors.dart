import '../l10n/app_localizations.dart';

/// One error model for the whole app. Every failure becomes an [AppError] with a kind that maps to a friendly sentence.
enum ErrorKind { network, server, auth, rateLimited, locked, notFound, forbidden, warming, unknown }

class AppError implements Exception {
  const AppError(this.kind, [this.status, this.code]);
  final ErrorKind kind;
  final int? status;
  final String? code;

  /// Errors where waiting and retrying can help (Render cold start, flaky network).
  bool get retryable => kind == ErrorKind.network || kind == ErrorKind.server || kind == ErrorKind.warming;

  static AppError fromStatus(int status, String? code) {
    if (status == 401) return AppError(ErrorKind.auth, status, code);
    if (status == 429) return AppError(code == 'locked' ? ErrorKind.locked : ErrorKind.rateLimited, status, code);
    if (status == 404) return AppError(ErrorKind.notFound, status, code);
    if (status == 403) return AppError(ErrorKind.forbidden, status, code);
    if (status == 0) return AppError(ErrorKind.network, status, code);
    if (status >= 500) return AppError(ErrorKind.server, status, code);
    return AppError(ErrorKind.unknown, status, code);
  }

  String message(L l) => switch (kind) {
        ErrorKind.network => l.errNetwork,
        ErrorKind.server => l.errServer,
        ErrorKind.auth => l.errAuth,
        ErrorKind.rateLimited => l.errRate,
        ErrorKind.locked => l.errLocked,
        ErrorKind.warming => l.warming,
        ErrorKind.forbidden => l.errForbidden,
        ErrorKind.notFound || ErrorKind.unknown => l.errUnknown,
      };

  @override
  String toString() => 'AppError($kind, $status, $code)';
}
