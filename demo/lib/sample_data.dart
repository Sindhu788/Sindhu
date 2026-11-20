import 'dart:math' as math;

/// Deterministic SYNTHETIC sample data. Never derived from any real result: every number comes from this seeded generator.
/// Vocabulary (neutral skin): Cell = a group of experiments, Experiment = one idea under test, Score = how well it is doing,
/// Pattern = something the system noticed, Event = something that happened, Environment = the current conditions.
class Rng {
  Rng(this._s);
  int _s;
  double next() {
    _s = (_s * 1103515245 + 12345) & 0x7fffffff;
    return _s / 0x7fffffff;
  }

  double gauss() {
    final u = math.max(next(), 1e-9), v = next();
    return math.sqrt(-2 * math.log(u)) * math.cos(2 * math.pi * v);
  }
}

class Experiment {
  Experiment(this.name, this.scores, this.patterns, this.events);
  final String name;
  final List<double> scores;
  final int patterns, events;
  double get score => scores.last;
}

class Cell {
  Cell(this.name, this.color, this.experiments);
  final String name;
  final int color;
  final List<Experiment> experiments;
  double get score => experiments.map((e) => e.score).reduce((a, b) => a + b) / experiments.length;
}

const seed = 20261120;
const cellNames = ['Aurora', 'Banyan', 'Cobalt', 'Delta', 'Ember', 'Fjord'];
const cellColors = [0xFF8B5CF6, 0xFFF48FBE, 0xFF4ADE80, 0xFF60A5FA, 0xFFFBBF24, 0xFF2DD4BF];
const environments = ['Calm', 'Breezy', 'Changing', 'Stormy'];

List<Cell> buildCells({int points = 120}) {
  final r = Rng(seed);
  return [
    for (var c = 0; c < cellNames.length; c++)
      Cell(cellNames[c], cellColors[c], [
        for (var e = 0; e < 3; e++)
          () {
            var v = 50.0;
            final drift = (r.next() - 0.45) * 0.3;
            final s = <double>[];
            for (var i = 0; i < points; i++) {
              v = (v + drift + r.gauss() * 1.2).clamp(5.0, 95.0);
              s.add(v);
            }
            return Experiment('${cellNames[c]} ${e + 1}', s, 3 + (r.next() * 20).floor(), 10 + (r.next() * 90).floor());
          }(),
      ]),
  ];
}

/// "Live" continuation: the same deterministic generator keeps producing the next points (for the moving chart).
class LiveFeed {
  LiveFeed(this.last, {int salt = 7}) : _r = Rng(seed + salt);
  double last;
  final Rng _r;
  double step() => last = (last + _r.gauss() * 1.1).clamp(5.0, 95.0);
}

String environmentNow(int tick) => environments[(tick ~/ 5) % environments.length];

/// "Learning rounds": which brain node is lit at a given tick (deterministic order).
List<int> litNodes(int round, int nodes) {
  final r = Rng(seed + round);
  return [for (var i = 0; i < 4; i++) (r.next() * nodes).floor()];
}
