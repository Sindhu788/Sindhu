import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../l10n/strings.dart';
import 'api.dart';

final tokenStoreProvider = Provider<TokenStore>((ref) => TokenStore());
final apiProvider = Provider<Api>((ref) => Api(ref.watch(tokenStoreProvider)));

class LangNotifier extends StateNotifier<Lang> {
  LangNotifier() : super(Lang.en) {
    _load();
  }
  Future<void> _load() async {
    final p = await SharedPreferences.getInstance();
    state = p.getString('lang') == 'hi' ? Lang.hi : Lang.en;
  }

  Future<void> toggle() async {
    state = state == Lang.en ? Lang.hi : Lang.en;
    final p = await SharedPreferences.getInstance();
    await p.setString('lang', state == Lang.hi ? 'hi' : 'en');
  }
}

final langProvider = StateNotifierProvider<LangNotifier, Lang>((ref) => LangNotifier());
final stringsProvider = Provider<S>((ref) => S(ref.watch(langProvider)));
final themeModeProvider = StateProvider<ThemeMode>((ref) => ThemeMode.dark);
