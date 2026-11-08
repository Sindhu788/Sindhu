"""Master plan X03: feed-down auto-pause for NEW entries.

What: FeedGuard watches how fresh the live candle feed is. When no fresh data has arrived for too long (the exchange is
unreachable, or it answers but the newest closed candle stops advancing) it pauses NEW entries, and it resumes on its
own after `resume_after_ok_checks` consecutive fresh observations.

Why: signals computed on a frozen or lagging feed are computed on yesterday's market. Waiting is cheaper than trading
blind. This is a paper-trading system; nothing here places or cancels orders.

Scope: this guard ONLY gates new entries. Managing existing positions (stops, targets, exits) is NOT its job and must
keep running through its own path even while the guard is paused.

Rules:
- Limit = the larger of pause_after_s and one entry-timeframe candle period (so 1m -> 180 s, 15m -> 900 s, 1h -> 3600 s).
- An observation reports the open time of the newest CLOSED candle. The next candle is due to close at
  newest_open + 2 * period; "no fresh data" time is how long past that moment now_ms is (the delay).
- Fresh observation: delay <= fresh_grace_s (small allowance for exchange latency).
- observe_failure(now_ms) (exchange unreachable) counts as no data: the delay keeps growing from the last known candle
  (or from the first failure when nothing was ever observed).
- Paused when delay > limit. While paused, resume after `resume_after_ok_checks` consecutive fresh observations;
  any non-fresh observation or failure resets that streak.
- observe()/observe_failure() return "paused" or "resumed" when the paused state changes, else None.
Thread-safe, deterministic (time is always passed in), no network.
"""
import threading
from datetime import datetime, timezone

from paper_trading.data_quality import timeframe_ms

PAUSED_MESSAGE = "Data delayed, entries paused."


def _iso(ms):
    if ms is None:
        return None
    return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).isoformat()


class FeedGuard:
    def __init__(self, pause_after_s=180, resume_after_ok_checks=2, *, fresh_grace_s=15, alert_on_pause=False):
        self.alert_on_pause = bool(alert_on_pause)
        self.pause_after_ms = int(pause_after_s * 1000)
        self.resume_after_ok_checks = max(1, int(resume_after_ok_checks))
        self.fresh_grace_ms = int(fresh_grace_s * 1000)
        self._lock = threading.Lock()
        self._period_ms = 60_000
        self._newest_open_ms = None
        self._first_failure_ms = None
        self._paused = False
        self._since_ms = None
        self._reason = ""
        self._ok_streak = 0

    def limit_ms(self, timeframe=None):
        period = timeframe_ms(timeframe) if timeframe else self._period_ms
        return max(self.pause_after_ms, period)

    def _delay_ms(self, now_ms):
        if self._newest_open_ms is None:
            return 0 if self._first_failure_ms is None else now_ms - self._first_failure_ms
        return now_ms - (self._newest_open_ms + 2 * self._period_ms)

    def _evaluate(self, now_ms, fresh, reason):
        """Update streak / paused state; returns 'paused', 'resumed' or None. Caller holds the lock."""
        if fresh:
            self._ok_streak += 1
            if self._paused and self._ok_streak >= self.resume_after_ok_checks:
                self._paused, self._since_ms, self._reason = False, None, ""
                return "resumed"
            return None
        self._ok_streak = 0
        delay = self._delay_ms(now_ms)
        if not self._paused and delay > max(self.pause_after_ms, self._period_ms):
            self._paused = True
            self._since_ms = now_ms
            self._reason = f"{reason}: no fresh data for {delay // 1000}s"
            return "paused"
        if self._paused:
            self._reason = f"{reason}: no fresh data for {delay // 1000}s"
        return None

    def observe(self, newest_closed_open_ms, timeframe, now_ms):
        """Record a successful feed read: open time (ms) of the newest closed candle on the entry timeframe."""
        now_ms = int(now_ms)
        with self._lock:
            self._period_ms = timeframe_ms(timeframe)
            if newest_closed_open_ms is not None:
                newest = int(newest_closed_open_ms)
                if self._newest_open_ms is None or newest > self._newest_open_ms:
                    self._newest_open_ms = newest
            self._first_failure_ms = None
            fresh = self._newest_open_ms is not None and self._delay_ms(now_ms) <= self.fresh_grace_ms
            ev = self._evaluate(now_ms, fresh, "feed behind")
        self._alert(ev)
        return ev

    def observe_failure(self, now_ms):
        """Record a failed feed read (exchange unreachable). Counts as no data."""
        now_ms = int(now_ms)
        with self._lock:
            if self._newest_open_ms is None and self._first_failure_ms is None:
                self._first_failure_ms = now_ms
            ev = self._evaluate(now_ms, False, "exchange unreachable")
        self._alert(ev)
        return ev

    def _alert(self, ev):
        """Master plan V3 X15: owner's private chat when entries get paused (fail-soft, outside the lock)."""
        if ev == "paused" and self.alert_on_pause:
            try:
                from paper_trading import alert_hooks
                alert_hooks.fire("Data feed delayed, entries paused", self.status().get("reason", ""), "WARN")
            except Exception:
                pass

    @property
    def paused(self):
        with self._lock:
            return self._paused

    def entries_allowed(self):
        return not self.paused

    def status(self):
        with self._lock:
            return {"paused": self._paused, "reason": self._reason, "since": _iso(self._since_ms),
                    "message": PAUSED_MESSAGE if self._paused else ""}

    def reset(self):
        with self._lock:
            self._newest_open_ms = None
            self._first_failure_ms = None
            self._paused, self._since_ms, self._reason, self._ok_streak = False, None, "", 0


GUARD = FeedGuard(alert_on_pause=True)
