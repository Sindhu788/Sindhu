import 'dart:convert';

import 'sha256.dart';

/// Guest codes for the offline demo (same rules and same key as the owner's server module demo_guests.py).
/// code = base32( slot | expiry minutes since 2026-01-01 UTC (3 bytes) | HMAC-SHA256(key, those 4 bytes)[:6] ), 16 characters.
/// The key is PUBLIC BY DESIGN: it ships inside this app. The demo holds only synthetic sample data, so a forged code opens nothing
/// real. Limits: a code cannot be revoked early (the app never goes online) and the phone clock decides expiry.
const guestKey = 'sindhu-intelligence-demo-guest-v1';
const maxHours = 72;
final _epoch = DateTime.utc(2026, 1, 1);
const _alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';

class GuestPass {
  const GuestPass(this.slot, this.expiresAt);
  final String slot;
  final DateTime expiresAt;
}

List<int>? _b32decode(String s) {
  var bits = 0, value = 0;
  final out = <int>[];
  for (final ch in s.split('')) {
    final v = _alphabet.indexOf(ch);
    if (v < 0) return null;
    value = (value << 5) | v;
    bits += 5;
    if (bits >= 8) {
      bits -= 8;
      out.add((value >> bits) & 0xff);
    }
  }
  return out;
}

String b32encode(List<int> data) {
  var bits = 0, value = 0;
  final sb = StringBuffer();
  for (final b in data) {
    value = (value << 8) | b;
    bits += 8;
    while (bits >= 5) {
      bits -= 5;
      sb.write(_alphabet[(value >> bits) & 31]);
    }
  }
  if (bits > 0) sb.write(_alphabet[(value << (5 - bits)) & 31]);
  return sb.toString();
}

List<int> _mac(List<int> payload) => hmacSha256(utf8.encode(guestKey), payload).sublist(0, 6);

/// Used by tests (and to show how the server builds a code).
String makeCode(int slot, DateTime expiresAt) {
  final minutes = expiresAt.toUtc().difference(_epoch).inMinutes;
  final payload = [slot, (minutes >> 16) & 0xff, (minutes >> 8) & 0xff, minutes & 0xff];
  final raw = b32encode([...payload, ..._mac(payload)]);
  return [for (var i = 0; i < 16; i += 4) raw.substring(i, i + 4)].join('-');
}

enum CodeProblem { format, signature, expired, tooLong }

/// Returns the pass, or throws a [CodeProblem].
GuestPass verifyCode(String code, {DateTime? now}) {
  final t = (now ?? DateTime.now()).toUtc();
  final s = code.toUpperCase().replaceAll(RegExp(r'[^A-Z0-9]'), '');
  if (s.length != 16) throw CodeProblem.format;
  final raw = _b32decode(s);
  if (raw == null || raw.length < 10) throw CodeProblem.format;
  final payload = raw.sublist(0, 4), mac = raw.sublist(4, 10);
  final want = _mac(payload);
  var diff = 0;
  for (var i = 0; i < 6; i++) {
    diff |= want[i] ^ mac[i];
  }
  if (diff != 0) throw CodeProblem.signature;
  if (payload[0] > 4) throw CodeProblem.format;
  final exp = _epoch.add(Duration(minutes: (payload[1] << 16) | (payload[2] << 8) | payload[3]));
  if (!exp.isAfter(t)) throw CodeProblem.expired;
  if (exp.difference(t) > const Duration(hours: maxHours, minutes: 1)) throw CodeProblem.tooLong;
  return GuestPass('G${payload[0] + 1}', exp);
}
