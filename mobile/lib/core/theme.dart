import 'package:flutter/material.dart';

/// Design tokens (docs/MOBILE_DESIGN_SYSTEM.md). Dark first. Status colours have separate light-theme values so text stays AA.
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
  static const surfaceHighLight = Color(0xFFF0E9FF);
  static const textLight = Color(0xFF1B1233);
  static const mutedLight = Color(0xFF5E5480);
  static const good = Color(0xFF4ADE80);
  static const warn = Color(0xFFFBBF24);
  static const bad = Color(0xFFF87171);
  static const goodLight = Color(0xFF15803D);
  static const warnLight = Color(0xFFB45309);
  static const badLight = Color(0xFFDC2626);
  static const radius = 14.0;
  static const s4 = 4.0, s8 = 8.0, s12 = 12.0, s16 = 16.0, s24 = 24.0;

  static bool isDark(BuildContext c) => Theme.of(c).brightness == Brightness.dark;
  static Color brandOf(BuildContext c) => isDark(c) ? violet : violetLight;
  static Color goodOf(BuildContext c) => isDark(c) ? good : goodLight;
  static Color warnOf(BuildContext c) => isDark(c) ? warn : warnLight;
  static Color badOf(BuildContext c) => isDark(c) ? bad : badLight;
  static Color mutedOf(BuildContext c) => isDark(c) ? mutedDark : mutedLight;
  static Color surfaceHighOf(BuildContext c) => isDark(c) ? surfaceHighDark : surfaceHighLight;
  static Color signOf(BuildContext c, num? v) => v == null || v.abs() < 0.005 ? mutedOf(c) : (v > 0 ? goodOf(c) : badOf(c));
}

ThemeData buildTheme(Brightness b) {
  final dark = b == Brightness.dark;
  final scheme = ColorScheme(
    brightness: b,
    primary: dark ? Tok.violet : Tok.violetLight,
    onPrimary: Colors.white,
    secondary: dark ? Tok.pink : Tok.pinkLight,
    onSecondary: Tok.bgDark,
    error: dark ? Tok.bad : Tok.badLight,
    onError: Colors.white,
    surface: dark ? Tok.surfaceDark : Colors.white,
    onSurface: dark ? Tok.textDark : Tok.textLight,
    onSurfaceVariant: dark ? Tok.mutedDark : Tok.mutedLight,
    surfaceContainerHighest: dark ? Tok.surfaceHighDark : Tok.surfaceHighLight,
  );
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: dark ? Tok.bgDark : Tok.bgLight,
    fontFamily: 'Inter',
    appBarTheme: AppBarTheme(backgroundColor: dark ? Tok.bgDark : Tok.bgLight, elevation: 0, scrolledUnderElevation: 0, centerTitle: false),
    cardTheme: CardThemeData(
      color: dark ? Tok.surfaceDark : Colors.white,
      elevation: 0,
      margin: EdgeInsets.zero,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Tok.radius)),
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: dark ? Tok.surfaceDark : Colors.white,
      indicatorColor: (dark ? Tok.violet : Tok.violetLight).withValues(alpha: 0.22),
      labelBehavior: NavigationDestinationLabelBehavior.alwaysShow,
    ),
    chipTheme: ChipThemeData(shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20))),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: dark ? Tok.surfaceHighDark : Tok.surfaceHighLight,
      border: OutlineInputBorder(borderRadius: BorderRadius.circular(Tok.radius), borderSide: BorderSide.none),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(minimumSize: const Size(48, 52), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Tok.radius))),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(minimumSize: const Size(48, 48), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Tok.radius))),
    ),
    bottomSheetTheme: BottomSheetThemeData(backgroundColor: dark ? Tok.surfaceDark : Colors.white, showDragHandle: true),
  );
}
