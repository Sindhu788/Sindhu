import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:path_provider/path_provider.dart';
import 'package:share_plus/share_plus.dart';

import '../../app/providers.dart';
import '../../core/errors.dart';
import '../../core/theme.dart';
import '../../data/grand.dart';
import '../../l10n/app_localizations.dart';

/// U19 / U15: export CSV or PDF (owner app only; the server answers 403 to demo devices). The file is written to the app's private
/// cache folder and handed to Android's share sheet; nothing is uploaded anywhere by the app itself.
Future<void> exportFile(BuildContext context, WidgetRef ref, String path, String filename) async {
  final l = L.of(context);
  final messenger = ScaffoldMessenger.of(context);
  try {
    final bytes = await ref.read(apiProvider).download(path);
    final dir = await getTemporaryDirectory();
    final f = File('${dir.path}/$filename');
    await f.writeAsBytes(bytes, flush: true);
    await Share.shareXFiles([XFile(f.path)], subject: filename);
  } on AppError catch (e) {
    messenger.showSnackBar(SnackBar(content: Text(e.message(l))));
  } catch (_) {
    messenger.showSnackBar(SnackBar(content: Text(l.gExportFailed)));
  }
}

class ExportButtons extends ConsumerWidget {
  const ExportButtons({super.key, required this.what});
  final String what;
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    if (!flagOn(ref, 'u_export')) return const SizedBox.shrink();
    final l = L.of(context);
    return Padding(
      padding: const EdgeInsets.only(top: Tok.s8),
      child: Wrap(spacing: Tok.s8, children: [
        OutlinedButton.icon(
            onPressed: () => exportFile(context, ref, '/export/$what.csv', 'sindhu_$what.csv'), icon: const Icon(Icons.table_chart_outlined), label: Text(l.gExportCsv)),
        OutlinedButton.icon(
            onPressed: () => exportFile(context, ref, '/export/$what.pdf', 'sindhu_$what.pdf'), icon: const Icon(Icons.picture_as_pdf_outlined), label: Text(l.gExportPdf)),
      ]),
    );
  }
}
