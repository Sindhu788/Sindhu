import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'guest_code.dart';
import 'sample_data.dart';

/// SINDHU Intelligence: an offline showcase of the SINDHU design (animated brain, progress rings, live-moving charts, smooth
/// transitions). Every number is synthetic sample data from sample_data.dart. No network, no account, no real data.
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final prefs = await SharedPreferences.getInstance();
  runApp(DemoApp(prefs: prefs));
}

const violet = Color(0xFF8B5CF6);
const pink = Color(0xFFF48FBE);
const demoLabel = 'Demo — sample data';

ThemeData demoTheme(Brightness b) => ThemeData(
      useMaterial3: true,
      brightness: b,
      colorScheme: ColorScheme.fromSeed(seedColor: violet, brightness: b),
      scaffoldBackgroundColor: b == Brightness.dark ? const Color(0xFF120A24) : const Color(0xFFFAF7FF),
      pageTransitionsTheme: const PageTransitionsTheme(builders: {TargetPlatform.android: ZoomPageTransitionsBuilder()}),
    );

class DemoApp extends StatefulWidget {
  const DemoApp({super.key, required this.prefs, this.now});
  final SharedPreferences prefs;
  final DateTime Function()? now;
  @override
  State<DemoApp> createState() => _DemoAppState();
}

class _DemoAppState extends State<DemoApp> {
  GuestPass? pass;
  Timer? _expiry;

  DateTime _now() => (widget.now ?? DateTime.now)().toUtc();

  @override
  void initState() {
    super.initState();
    final code = widget.prefs.getString('code');
    if (code != null) {
      try {
        _open(verifyCode(code, now: _now()));
      } on CodeProblem {
        widget.prefs.remove('code');
      }
    }
  }

  void _open(GuestPass p) {
    pass = p;
    _expiry?.cancel();
    _expiry = Timer(p.expiresAt.difference(_now()), () {
      widget.prefs.remove('code');
      if (mounted) setState(() => pass = null);
    });
  }

  @override
  void dispose() {
    _expiry?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'SINDHU Intelligence',
        debugShowCheckedModeBanner: false,
        theme: demoTheme(Brightness.light),
        darkTheme: demoTheme(Brightness.dark),
        themeMode: ThemeMode.dark,
        home: pass == null
            ? GateScreen(
                now: _now,
                onPass: (code, p) async {
                  await widget.prefs.setString('code', code);
                  setState(() => _open(p));
                })
            : HomeScreen(
                pass: pass!,
                onLeave: () async {
                  await widget.prefs.remove('code');
                  setState(() => pass = null);
                }),
      );
}

class DemoBanner extends StatelessWidget {
  const DemoBanner({super.key});
  @override
  Widget build(BuildContext context) => Semantics(
        label: demoLabel,
        excludeSemantics: true,
        child: Container(
          width: double.infinity,
          padding: const EdgeInsets.symmetric(vertical: 4),
          color: pink.withValues(alpha: 0.18),
          child: const Text(demoLabel, textAlign: TextAlign.center, style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600)),
        ),
      );
}

// ------------------------------------------------------------------ guest gate
class GateScreen extends StatefulWidget {
  const GateScreen({super.key, required this.onPass, required this.now});
  final void Function(String code, GuestPass pass) onPass;
  final DateTime Function() now;
  @override
  State<GateScreen> createState() => _GateScreenState();
}

class _GateScreenState extends State<GateScreen> {
  final _c = TextEditingController();
  String? error;
  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  void _go() {
    try {
      final p = verifyCode(_c.text, now: widget.now());
      widget.onPass(_c.text, p);
    } on CodeProblem catch (e) {
      setState(() => error = switch (e) {
            CodeProblem.expired => 'This guest code has expired. Ask for a new one.',
            CodeProblem.signature => 'This code is not valid.',
            _ => 'Please type the 16-character code (XXXX-XXXX-XXXX-XXXX).',
          });
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        body: SafeArea(
          child: Column(children: [
            const DemoBanner(),
            Expanded(
              child: ListView(padding: const EdgeInsets.all(24), children: [
                const SizedBox(height: 24),
                const SizedBox(height: 180, child: Brain()),
                const SizedBox(height: 16),
                Text('SINDHU Intelligence', textAlign: TextAlign.center, style: Theme.of(context).textTheme.headlineSmall),
                const SizedBox(height: 8),
                const Text('A learning system that runs experiments and explains what it finds.', textAlign: TextAlign.center),
                const SizedBox(height: 24),
                TextField(
                  controller: _c,
                  textCapitalization: TextCapitalization.characters,
                  decoration: InputDecoration(labelText: 'Guest code', errorText: error, border: const OutlineInputBorder()),
                  onSubmitted: (_) => _go(),
                ),
                const SizedBox(height: 12),
                FilledButton(onPressed: _go, child: const Text('Open demo')),
                const SizedBox(height: 16),
                const Text('Guest codes last 1 hour by default. Everything inside is sample data made up for this demo.',
                    textAlign: TextAlign.center, style: TextStyle(fontSize: 12)),
              ]),
            ),
          ]),
        ),
      );
}

// ------------------------------------------------------------------ home
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key, required this.pass, required this.onLeave});
  final GuestPass pass;
  final VoidCallback onLeave;
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final cells = buildCells();
  int tab = 0;
  @override
  Widget build(BuildContext context) {
    final pages = [OverviewPage(cells: cells), CellsPage(cells: cells), AboutPage(pass: widget.pass, onLeave: widget.onLeave)];
    return Scaffold(
      appBar: AppBar(title: const Text('SINDHU Intelligence')),
      body: Column(children: [
        const DemoBanner(),
        Expanded(child: AnimatedSwitcher(duration: const Duration(milliseconds: 300), child: KeyedSubtree(key: ValueKey(tab), child: pages[tab]))),
      ]),
      bottomNavigationBar: NavigationBar(
        selectedIndex: tab,
        onDestinationSelected: (i) => setState(() => tab = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.psychology_outlined), label: 'Overview'),
          NavigationDestination(icon: Icon(Icons.grid_view), label: 'Cells'),
          NavigationDestination(icon: Icon(Icons.info_outline), label: 'About'),
        ],
      ),
    );
  }
}

bool reduceMotion(BuildContext c) => MediaQuery.maybeDisableAnimationsOf(c) ?? false;

class OverviewPage extends StatefulWidget {
  const OverviewPage({super.key, required this.cells});
  final List<Cell> cells;
  @override
  State<OverviewPage> createState() => _OverviewPageState();
}

class _OverviewPageState extends State<OverviewPage> {
  Timer? _t;
  int tick = 0;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _t?.cancel();
    if (!reduceMotion(context)) _t = Timer.periodic(const Duration(seconds: 2), (_) => setState(() => tick++));
  }

  @override
  void dispose() {
    _t?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final env = environmentNow(tick);
    final avg = widget.cells.map((c) => c.score).reduce((a, b) => a + b) / widget.cells.length;
    final patterns = widget.cells.expand((c) => c.experiments).fold<int>(0, (a, e) => a + e.patterns);
    final events = widget.cells.expand((c) => c.experiments).fold<int>(0, (a, e) => a + e.events);
    return ListView(padding: const EdgeInsets.all(16), children: [
      Card(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(children: [
            SizedBox(height: 200, child: Brain(round: tick)),
            Text('Learning round ${tick + 1}', style: Theme.of(context).textTheme.titleMedium),
          ]),
        ),
      ),
      const SizedBox(height: 12),
      Wrap(alignment: WrapAlignment.spaceEvenly, spacing: 16, runSpacing: 16, children: [
        Ring(value: avg / 100, label: 'Average score', center: avg.toStringAsFixed(0)),
        Ring(value: (patterns % 100) / 100, label: 'Patterns found', center: '$patterns'),
        Ring(value: (events % 300) / 300, label: 'Events', center: '$events'),
      ]),
      const SizedBox(height: 12),
      Card(
        child: ListTile(
          leading: const Icon(Icons.air),
          title: const Text('Environment'),
          trailing: AnimatedSwitcher(
              duration: const Duration(milliseconds: 400), child: Text(env, key: ValueKey(env), style: const TextStyle(fontWeight: FontWeight.w700))),
        ),
      ),
      const SizedBox(height: 12),
      const Text('All numbers on this screen are generated sample data.', textAlign: TextAlign.center, style: TextStyle(fontSize: 12)),
    ]);
  }
}

class CellsPage extends StatelessWidget {
  const CellsPage({super.key, required this.cells});
  final List<Cell> cells;
  @override
  Widget build(BuildContext context) => ListView(padding: const EdgeInsets.all(16), children: [
        for (final c in cells)
          Card(
            child: ExpansionTile(
              leading: CircleAvatar(backgroundColor: Color(c.color)),
              title: Text('Cell ${c.name}'),
              subtitle: Text('Score ${c.score.toStringAsFixed(1)}'),
              children: [
                for (final e in c.experiments)
                  ListTile(
                    title: Text('Experiment ${e.name}'),
                    subtitle: Text('${e.patterns} patterns · ${e.events} events'),
                    trailing: Text(e.score.toStringAsFixed(1)),
                    onTap: () => Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => ExperimentPage(e: e, color: Color(c.color)))),
                  ),
              ],
            ),
          ),
      ]);
}

class ExperimentPage extends StatefulWidget {
  const ExperimentPage({super.key, required this.e, required this.color});
  final Experiment e;
  final Color color;
  @override
  State<ExperimentPage> createState() => _ExperimentPageState();
}

class _ExperimentPageState extends State<ExperimentPage> {
  late final List<double> pts = [...widget.e.scores];
  late final feed = LiveFeed(pts.last, salt: widget.e.name.hashCode & 0xff);
  Timer? _t;
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _t?.cancel();
    if (!reduceMotion(context)) {
      _t = Timer.periodic(const Duration(milliseconds: 900), (_) => setState(() {
            pts.add(feed.step());
            if (pts.length > 160) pts.removeAt(0);
          }));
    }
  }

  @override
  void dispose() {
    _t?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: Text('Experiment ${widget.e.name}')),
        body: Column(children: [
          const DemoBanner(),
          Padding(
            padding: const EdgeInsets.all(16),
            child: Semantics(
              label: 'Score chart, latest ${pts.last.toStringAsFixed(1)}',
              child: SizedBox(height: 220, child: CustomPaint(size: Size.infinite, painter: LinePainter(pts, widget.color))),
            ),
          ),
          ListTile(title: const Text('Score now'), trailing: Text(pts.last.toStringAsFixed(1), style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700))),
          ListTile(title: const Text('Patterns'), trailing: Text('${widget.e.patterns}')),
          ListTile(title: const Text('Events'), trailing: Text('${widget.e.events}')),
        ]),
      );
}

class AboutPage extends StatelessWidget {
  const AboutPage({super.key, required this.pass, required this.onLeave});
  final GuestPass pass;
  final VoidCallback onLeave;
  @override
  Widget build(BuildContext context) {
    final left = pass.expiresAt.difference(DateTime.now().toUtc());
    return ListView(padding: const EdgeInsets.all(16), children: [
      const ListTile(
          leading: Icon(Icons.auto_awesome),
          title: Text('What is this?'),
          subtitle: Text('A showcase of an engineering project: a system that runs many small experiments, measures them honestly and '
              'explains the results in plain words. This demo shows the design with made-up sample data.')),
      const ListTile(leading: Icon(Icons.wifi_off), title: Text('Offline'), subtitle: Text('This app has no internet access and holds no real data.')),
      ListTile(
          leading: const Icon(Icons.badge_outlined),
          title: Text('Guest ${pass.slot}'),
          subtitle: Text(left.isNegative ? 'Session ended' : 'Session ends in ${left.inMinutes} min')),
      const SizedBox(height: 12),
      OutlinedButton.icon(onPressed: onLeave, icon: const Icon(Icons.logout), label: const Text('End session')),
    ]);
  }
}

// ------------------------------------------------------------------ animation pieces
/// The animated brain: nodes on two rings with links; during "learning rounds" a few nodes light up and pulse.
class Brain extends StatefulWidget {
  const Brain({super.key, this.round = 0});
  final int round;
  @override
  State<Brain> createState() => _BrainState();
}

class _BrainState extends State<Brain> with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 1600));
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (reduceMotion(context)) {
      _c.stop();
      _c.value = 0.5;
    } else if (!_c.isAnimating) {
      _c.repeat(reverse: true);
    }
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Semantics(
        label: 'Animated brain, learning round ${widget.round + 1}',
        child: AnimatedBuilder(
          animation: _c,
          builder: (_, __) => CustomPaint(size: Size.infinite, painter: BrainPainter(_c.value, litNodes(widget.round, 14))),
        ),
      );
}

class BrainPainter extends CustomPainter {
  BrainPainter(this.t, this.lit);
  final double t;
  final List<int> lit;
  @override
  void paint(Canvas canvas, Size size) {
    final c = size.center(Offset.zero);
    final r = math.min(size.width, size.height) / 2 - 12;
    final nodes = <Offset>[
      for (var i = 0; i < 8; i++) c + Offset(math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)) * r,
      for (var i = 0; i < 6; i++) c + Offset(math.cos(i * math.pi / 3 + 0.5), math.sin(i * math.pi / 3 + 0.5)) * r * 0.5,
    ];
    final link = Paint()
      ..color = violet.withValues(alpha: 0.25)
      ..strokeWidth = 1.2;
    for (var i = 0; i < nodes.length; i++) {
      for (var j = i + 1; j < nodes.length; j++) {
        if ((i + j) % 3 == 0) canvas.drawLine(nodes[i], nodes[j], link);
      }
    }
    for (var i = 0; i < nodes.length; i++) {
      final on = lit.contains(i);
      final rad = on ? 7 + 4 * t : 5.0;
      if (on) canvas.drawCircle(nodes[i], rad * 2.2, Paint()..color = pink.withValues(alpha: 0.18 * (1 - t) + 0.08));
      canvas.drawCircle(nodes[i], rad, Paint()..color = on ? pink : violet);
    }
  }

  @override
  bool shouldRepaint(BrainPainter oldDelegate) => oldDelegate.t != t || oldDelegate.lit != lit;
}

/// Animated progress ring.
class Ring extends StatelessWidget {
  const Ring({super.key, required this.value, required this.label, required this.center});
  final double value;
  final String label, center;
  @override
  Widget build(BuildContext context) => Semantics(
        label: '$label $center',
        excludeSemantics: true,
        child: TweenAnimationBuilder<double>(
          tween: Tween(begin: reduceMotion(context) ? value : 0, end: value.clamp(0, 1)),
          duration: reduceMotion(context) ? Duration.zero : const Duration(milliseconds: 1200),
          curve: Curves.easeOutCubic,
          builder: (c, v, _) => Column(children: [
            SizedBox(
              width: 88,
              height: 88,
              child: Stack(alignment: Alignment.center, children: [
                SizedBox(
                    width: 88,
                    height: 88,
                    child: CircularProgressIndicator(value: v, strokeWidth: 8, color: violet, backgroundColor: violet.withValues(alpha: 0.15))),
                Text(center, style: const TextStyle(fontWeight: FontWeight.w700)),
              ]),
            ),
            const SizedBox(height: 6),
            Text(label, style: const TextStyle(fontSize: 12)),
          ]),
        ),
      );
}

class LinePainter extends CustomPainter {
  LinePainter(this.pts, this.color);
  final List<double> pts;
  final Color color;
  @override
  void paint(Canvas canvas, Size size) {
    if (pts.length < 2) return;
    final lo = pts.reduce(math.min), hi = pts.reduce(math.max);
    final span = (hi - lo).abs() < 1e-9 ? 1.0 : hi - lo;
    final path = Path();
    for (var i = 0; i < pts.length; i++) {
      final x = i / (pts.length - 1) * size.width;
      final y = size.height - (pts[i] - lo) / span * size.height;
      i == 0 ? path.moveTo(x, y) : path.lineTo(x, y);
    }
    canvas.drawPath(
        path,
        Paint()
          ..color = color
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2.5);
    final fill = Path.from(path)
      ..lineTo(size.width, size.height)
      ..lineTo(0, size.height)
      ..close();
    canvas.drawPath(fill, Paint()..color = color.withValues(alpha: 0.12));
  }

  @override
  bool shouldRepaint(LinePainter oldDelegate) => true;
}
