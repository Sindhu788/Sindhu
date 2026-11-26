import 'dart:convert';
import 'dart:math';

import 'package:crypto/crypto.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:local_auth/local_auth.dart';

/// Mobile P3 Part C: app lock. 6-digit PIN stored ONLY as a salted, stretched hash (HMAC-SHA256, 20 000 rounds) in Android
/// Keystore-backed secure storage; optional biometric (local_auth). Locks on cold start and after 60 s in the background.
/// Wrong PIN: after 5 tries a 1-minute lockout, doubling on every further wrong PIN, capped at 30 minutes. The failure count and the
/// lockout end are stored too, so closing the app does not reset them. Works fully offline. The PIN is never logged.
const pinLength = 6;
const backgroundLockAfter = Duration(seconds: 60);
const freeTries = 5;
const maxLockout = Duration(minutes: 30);
const pinRounds = 20000;

/// 0 for the first 5 failures, then 1, 2, 4, 8, 16, 30, 30 ... minutes.
Duration lockoutFor(int failures) {
  if (failures < freeTries) return Duration.zero;
  final n = failures - freeTries;
  if (n >= 5) return maxLockout;
  final m = Duration(minutes: 1 << n);
  return m > maxLockout ? maxLockout : m;
}

bool validPin(String pin) => pin.length == pinLength && RegExp(r'^\d{6}$').hasMatch(pin);

/// Salted, stretched hash of the PIN (never stored or logged in plain text).
String hashPin(String pin, String salt, {int rounds = pinRounds}) {
  final key = utf8.encode('sindhu-app-lock|$salt');
  var h = Hmac(sha256, key).convert(utf8.encode(pin)).bytes;
  for (var i = 1; i < rounds; i++) {
    h = Hmac(sha256, key).convert(h).bytes;
  }
  return base64Encode(h);
}

String newSalt() {
  final r = Random.secure();
  return base64Encode(List<int>.generate(16, (_) => r.nextInt(256)));
}

bool _sameText(String a, String b) {
  if (a.length != b.length) return false;
  var d = 0;
  for (var i = 0; i < a.length; i++) {
    d |= a.codeUnitAt(i) ^ b.codeUnitAt(i);
  }
  return d == 0;
}

abstract class LockStore {
  Future<String?> read(String k);
  Future<void> write(String k, String v);
  Future<void> delete(String k);
}

class SecureLockStore implements LockStore {
  SecureLockStore([FlutterSecureStorage? s]) : _s = s ?? const FlutterSecureStorage(aOptions: AndroidOptions(encryptedSharedPreferences: true));
  final FlutterSecureStorage _s;
  @override
  Future<String?> read(String k) => _s.read(key: 'lock_$k');
  @override
  Future<void> write(String k, String v) => _s.write(key: 'lock_$k', value: v);
  @override
  Future<void> delete(String k) => _s.delete(key: 'lock_$k');
}

class MemoryLockStore implements LockStore {
  final m = <String, String>{};
  @override
  Future<String?> read(String k) async => m[k];
  @override
  Future<void> write(String k, String v) async => m[k] = v;
  @override
  Future<void> delete(String k) async => m.remove(k);
}

abstract class Biometric {
  Future<bool> available();
  Future<bool> authenticate(String reason);
}

class DeviceBiometric implements Biometric {
  final _a = LocalAuthentication();
  @override
  Future<bool> available() async {
    try {
      return await _a.canCheckBiometrics && await _a.isDeviceSupported();
    } catch (_) {
      return false;
    }
  }

  @override
  Future<bool> authenticate(String reason) async {
    try {
      return await _a.authenticate(localizedReason: reason, options: const AuthenticationOptions(biometricOnly: true, stickyAuth: true));
    } catch (_) {
      return false;
    }
  }
}

class LockState {
  const LockState({this.ready = false, this.hasPin = false, this.locked = true, this.biometric = false, this.failures = 0, this.lockoutUntil});
  final bool ready, hasPin, locked, biometric;
  final int failures;
  final DateTime? lockoutUntil;
  LockState copy({bool? ready, bool? hasPin, bool? locked, bool? biometric, int? failures, DateTime? lockoutUntil, bool clearLockout = false}) =>
      LockState(
        ready: ready ?? this.ready,
        hasPin: hasPin ?? this.hasPin,
        locked: locked ?? this.locked,
        biometric: biometric ?? this.biometric,
        failures: failures ?? this.failures,
        lockoutUntil: clearLockout ? null : (lockoutUntil ?? this.lockoutUntil),
      );
}

enum UnlockResult { ok, wrong, lockedOut, noPin }

class LockController extends StateNotifier<LockState> {
  LockController(this.store, this.bio, {DateTime Function()? clock, this.readLimit = const Duration(seconds: 20)})
      : _clock = clock ?? (() => DateTime.now().toUtc()),
        super(const LockState());
  final LockStore store;
  final Biometric bio;
  final DateTime Function() _clock;
  final Duration readLimit;
  DateTime? _backgroundAt;

  DateTime get now => _clock();

  Future<void> load() async {
    try {
      // A slow store is not an empty store: a cold keystore can need several seconds. Wait for the real answer (up to [readLimit]) while the
      // app stays covered. Giving up after 3 s asked a phone that had a PIN to choose a new one on every restart (CI gate run 45740559377).
      final hash = await store.read('hash').timeout(readLimit);
      final f = int.tryParse(await store.read('failures') ?? '') ?? 0;
      final until = DateTime.tryParse(await store.read('lockout_until') ?? '');
      final bioOn = await store.read('biometric') == '1';
      if (!mounted) return;
      state = LockState(ready: true, hasPin: hash != null, locked: hash != null, biometric: bioOn, failures: f, lockoutUntil: until);
    } catch (_) {
      // Secure storage unreadable: stay covered (locked) instead of opening the app; the owner can still set a new PIN.
      if (mounted) state = const LockState(ready: true, hasPin: false, locked: true);
    }
  }

  /// Time left before the next try is allowed (zero when not locked out).
  Duration lockoutLeft() {
    final u = state.lockoutUntil;
    if (u == null) return Duration.zero;
    final left = u.difference(now);
    return left.isNegative ? Duration.zero : left;
  }

  Future<void> setPin(String pin) async {
    if (!validPin(pin)) throw ArgumentError('PIN must be 6 digits');
    if (!state.hasPin) {
      // Never overwrite a PIN that is there but could not be read in time: ask for that PIN instead.
      String? old;
      try {
        old = await store.read('hash').timeout(readLimit);
      } catch (_) {
        old = null; // unreadable storage: the owner may set a new PIN
      }
      if (old != null) {
        state = state.copy(ready: true, hasPin: true, locked: true);
        return;
      }
    }
    final salt = newSalt();
    await store.write('salt', salt);
    await store.write('hash', hashPin(pin, salt));
    await store.write('failures', '0');
    await store.delete('lockout_until');
    state = state.copy(ready: true, hasPin: true, locked: false, failures: 0, clearLockout: true);
  }

  /// Checks a PIN with the same lockout rules as unlocking (owner controls re-check with this too).
  Future<UnlockResult> verify(String pin) async {
    final hash = await store.read('hash'), salt = await store.read('salt');
    if (hash == null || salt == null) return UnlockResult.noPin;
    if (lockoutLeft() > Duration.zero) return UnlockResult.lockedOut;
    if (validPin(pin) && _sameText(hashPin(pin, salt), hash)) {
      await store.write('failures', '0');
      await store.delete('lockout_until');
      state = state.copy(failures: 0, clearLockout: true);
      return UnlockResult.ok;
    }
    final f = state.failures + 1;
    final lock = lockoutFor(f);
    await store.write('failures', '$f');
    if (lock > Duration.zero) {
      final until = now.add(lock);
      await store.write('lockout_until', until.toIso8601String());
      state = state.copy(failures: f, lockoutUntil: until);
      return UnlockResult.lockedOut;
    }
    state = state.copy(failures: f);
    return UnlockResult.wrong;
  }

  Future<UnlockResult> unlock(String pin) async {
    final r = await verify(pin);
    if (r == UnlockResult.ok) state = state.copy(locked: false);
    return r;
  }

  Future<bool> unlockWithBiometric(String reason) async {
    if (!state.biometric || !state.hasPin || lockoutLeft() > Duration.zero) return false;
    final ok = await bio.authenticate(reason);
    if (ok) state = state.copy(locked: false);
    return ok;
  }

  Future<bool> changePin(String oldPin, String newPin) async {
    if (await verify(oldPin) != UnlockResult.ok) return false;
    await setPin(newPin);
    return true;
  }

  Future<void> setBiometric(bool on) async {
    await store.write('biometric', on ? '1' : '0');
    state = state.copy(biometric: on);
  }

  void lockNow() {
    if (state.hasPin) state = state.copy(locked: true);
  }

  /// Keeps the FIRST moment the app left the screen: on the way back Android passes through "hidden" again, which must not
  /// restart the 60-second clock (found by the lifecycle widget test).
  void onBackground() => _backgroundAt ??= now;

  void onForeground() {
    final b = _backgroundAt;
    _backgroundAt = null;
    if (b != null && state.hasPin && now.difference(b) >= backgroundLockAfter) state = state.copy(locked: true);
  }
}

final lockStoreProvider = Provider<LockStore>((ref) => SecureLockStore());
final biometricProvider = Provider<Biometric>((ref) => DeviceBiometric());
final lockProvider = StateNotifierProvider<LockController, LockState>((ref) {
  final c = LockController(ref.watch(lockStoreProvider), ref.watch(biometricProvider));
  c.load();
  return c;
});
