"""Cheap per-stage wall-clock timer for the scan (Day 8). Pure in-memory counters: no database writes, no network, no files. It exists so that the next Cloud
scans show where the time goes (docs/SCAN_PROFILE.md section 15). Every method is safe to call from any thread and never raises, so it cannot break a scan.
Cost: two perf_counter() calls and one dictionary update per stage (about 1-3 microseconds)."""
import threading
import time
from contextlib import contextmanager


class StageTimer:
    def __init__(self):
        self._lock = threading.Lock()
        self.seconds = {}
        self.counts = {}

    def add(self, name, seconds):
        try:
            with self._lock:
                self.seconds[name] = self.seconds.get(name, 0.0) + seconds
                self.counts[name] = self.counts.get(name, 0) + 1
        except Exception:
            pass

    @contextmanager
    def stage(self, name):
        t0 = time.perf_counter()
        try:
            yield
        finally:
            self.add(name, time.perf_counter() - t0)

    def snapshot(self):
        with self._lock:
            return dict(self.seconds), dict(self.counts)

    def summary(self, order=None):
        try:
            sec, cnt = self.snapshot()
            names = [n for n in (order or []) if n in sec] + sorted(n for n in sec if n not in (order or []))
            return " | ".join(f"{n} {sec[n]:.1f}s x{cnt[n]}" for n in names)
        except Exception:
            return ""

    def delta_since(self, before):
        """Seconds per stage since a previous snapshot()[0] (used for the per-coin line)."""
        try:
            now, _ = self.snapshot()
            return {n: now[n] - before.get(n, 0.0) for n in now if now[n] - before.get(n, 0.0) > 0.0005}
        except Exception:
            return {}


# ---------------------------------------------------------------- master plan V3 S2: counts + rolling summary of the last scans
class ScanHistory:
    """The last `size` scans' stage seconds and counters, in memory only. rolling() gives p50/p95 per stage for /health/details."""

    def __init__(self, size=20):
        self._lock = threading.Lock()
        self._size = size
        self._rows = []            # [(total_s, {stage: seconds}, {counter: n})]

    def add(self, total_s, seconds, counters=None):
        try:
            with self._lock:
                self._rows.append((float(total_s), dict(seconds), dict(counters or {})))
                del self._rows[:-self._size]
        except Exception:
            pass

    @staticmethod
    def _pct(values, q):
        v = sorted(values)
        if not v:
            return None
        k = min(len(v) - 1, max(0, int(round(q * (len(v) - 1)))))
        return v[k]

    def rolling(self):
        try:
            with self._lock:
                rows = list(self._rows)
            if not rows:
                return {"scans": 0}
            names = sorted({n for _, s, _ in rows for n in s})
            counters = sorted({n for _, _, c in rows for n in c})
            out = {"scans": len(rows),
                   "total_s": {"p50": round(self._pct([r[0] for r in rows], 0.5), 1), "p95": round(self._pct([r[0] for r in rows], 0.95), 1)},
                   "stages_s": {}, "counts": {}}
            for n in names:
                vals = [s.get(n, 0.0) for _, s, _ in rows]
                out["stages_s"][n] = {"p50": round(self._pct(vals, 0.5), 2), "p95": round(self._pct(vals, 0.95), 2)}
            for n in counters:
                vals = [c.get(n, 0) for _, _, c in rows]
                out["counts"][n] = {"p50": self._pct(vals, 0.5), "p95": self._pct(vals, 0.95)}
            return out
        except Exception:
            return {"scans": 0}


HISTORY = ScanHistory(20)


def count(timer, name, n=1):
    """Add n to a per-scan counter kept on the StageTimer (attribute created on first use). Never raises."""
    try:
        with timer._lock:
            c = getattr(timer, "counters", None)
            if c is None:
                c = timer.counters = {}
            c[name] = c.get(name, 0) + n
    except Exception:
        pass
