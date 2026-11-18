import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/api.dart';
import '../../core/providers.dart';

class PairingScreen extends ConsumerStatefulWidget {
  const PairingScreen({super.key});
  @override
  ConsumerState<PairingScreen> createState() => _PairingState();
}

class _PairingState extends ConsumerState<PairingScreen> {
  final _code = TextEditingController();
  final _name = TextEditingController(text: 'My phone');
  bool _busy = false;
  String? _error;

  Future<void> _pair() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await ref.read(apiProvider).pair(_code.text.trim(), _name.text.trim());
      if (mounted) context.go('/connected');
    } on ApiError catch (e) {
      setState(() => _error = e.code == 'network' ? 'offline' : 'pairWrong');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = ref.watch(stringsProvider);
    return Scaffold(
      appBar: AppBar(title: Text(s.t('pairTitle')), actions: [
        TextButton(onPressed: () => ref.read(langProvider.notifier).toggle(), child: Text(s.t('language'))),
      ]),
      body: SafeArea(
        child: ListView(padding: const EdgeInsets.all(16), children: [
          Text(s.t('pairHelp')),
          const SizedBox(height: 16),
          TextField(
            key: const Key('codeField'),
            controller: _code,
            keyboardType: TextInputType.number,
            maxLength: 6,
            inputFormatters: [FilteringTextInputFormatter.digitsOnly],
            decoration: InputDecoration(labelText: s.t('code')),
            style: const TextStyle(fontSize: 24, letterSpacing: 6),
          ),
          TextField(controller: _name, maxLength: 40, decoration: InputDecoration(labelText: s.t('deviceName'))),
          const SizedBox(height: 8),
          if (_error != null) Text(s.t(_error!), style: TextStyle(color: Theme.of(context).colorScheme.error)),
          const SizedBox(height: 8),
          FilledButton(onPressed: _busy ? null : _pair, child: _busy ? const CircularProgressIndicator() : Text(s.t('pairButton'))),
          const SizedBox(height: 24),
          Text(s.t('paperOnly'), textAlign: TextAlign.center),
        ]),
      ),
    );
  }
}
