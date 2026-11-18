import 'package:flutter/material.dart';

/// Design tokens (docs/MOBILE_DESIGN_SYSTEM.md). Dark first.
class Tok {
  static const violet = Color(0xFF8B5CF6);
  static const violetLight = Color(0xFF6D3FE0);
  static const pink = Color(0xFFF48FBE);
  static const pinkLight = Color(0xFFD6568F);
  static const bgDark = Color(0xFF120A24);
  static const surfaceDark = Color(0xFF1B1233);
  static const surfaceHighDark = Color(0xFF261A47);
  static const textDark = Color(0xFFE9E4F5);
  static const mutedDark = Color(0xFFA79CC4);
  static const bgLight = Color(0xFFFAF7FF);
  static const textLight = Color(0xFF1B1233);
  static const good = Color(0xFF4ADE80);
  static const warn = Color(0xFFFBBF24);
  static const bad = Color(0xFFF87171);
  static const radius = 14.0;
}

ThemeData buildTheme(Brightness b) {
  final dark = b == Brightness.dark;
  final scheme = ColorScheme(
    brightness: b,
    primary: dark ? Tok.violet : Tok.violetLight,
    onPrimary: Colors.white,
    secondary: dark ? Tok.pink : Tok.pinkLight,
    onSecondary: Tok.bgDark,
    error: Tok.bad,
    onError: Colors.white,
    surface: dark ? Tok.surfaceDark : Colors.white,
    onSurface: dark ? Tok.textDark : Tok.textLight,
  );
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: dark ? Tok.bgDark : Tok.bgLight,
    fontFamily: 'Inter',
    cardTheme: CardThemeData(
      color: dark ? Tok.surfaceDark : Colors.white,
      elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Tok.radius)),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: dark ? Tok.surfaceHighDark : const Color(0xFFF0E9FF),
      border: OutlineInputBorder(borderRadius: BorderRadius.circular(Tok.radius), borderSide: BorderSide.none),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(minimumSize: const Size(48, 52), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Tok.radius))),
    ),
  );
}
