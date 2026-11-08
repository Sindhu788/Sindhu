"""Background job queue for parallel, resumable backtests (MASTER_PLAN_V3 O1 / Section 13).

Generic: the queue knows nothing about backtesting. The caller passes the work
function ``fn(job) -> dict``; the queue handles parallelism, priority, resume,
retries, backpressure and progress.

Job identity
------------
A job is ``(strategy_id, spec_hash, params, coin, window)``. Its ``job_id`` is
the sha1 of the canonical JSON of those five fields, so the same job always
gets the same id and a changed specification hash gives a new id.

Output
------
``<out_dir>/<strategy_id>/<job_id>.json`` written atomically (temp file in the
same directory + ``os.replace``). The record contains the ``spec_hash`` and a
``content_hash`` (sha1 of the canonical JSON of the record without that
field). A job is finished only if the file exists, parses, its job_id and
spec_hash match and the content hash verifies. Anything else (partial, corrupt,
other spec) is discarded and the job runs again.

Failure handling
----------------
A job whose ``fn`` raises (or whose worker process dies) is retried
``retries`` times (default 1); then a record with ``status == "FAILED_JOB"``
and an error summary is written and the queue continues. FAILED_JOB records
are not re-run on resume unless ``run(..., retry_failed=True)``.

Windows caveat
--------------
Workers are started with the ``spawn`` method, so ``fn`` must be a top-level
function of an importable module (picklable by reference: no lambdas, no
nested functions, no bound methods of unpicklable objects) and job ``params``
must be picklable/JSON-able. Scripts that call ``run()`` must guard their entry
point with ``if __name__ == "__main__":``.
"""

from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import os
import tempfile
import threading
import time
import traceback
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Union

STATUS_DONE = "DONE"
STATUS_FAILED = "FAILED_JOB"
RECORD_VERSION = 1


# --------------------------------------------------------------------------- helpers

def _canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)


def _normalize(obj: Any) -> Any:
    """Round-trip through canonical JSON so tuples/lists etc. compare equal."""
    return json.loads(_canonical(obj))


def _sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def content_hash(record: Mapping[str, Any]) -> str:
    body = {k: v for k, v in record.items() if k != "content_hash"}
    return _sha1(_canonical(body))


def _safe_dirname(name: str) -> str:
    keep = "".join(c if (c.isalnum() or c in "-_.") else "_" for c in str(name))
    return keep.strip(".") or "_"


# --------------------------------------------------------------------------- job

@dataclass(frozen=True)
class Job:
    strategy_id: str
    spec_hash: str
    params: Dict[str, Any] = field(default_factory=dict, hash=False, compare=False)
    coin: str = ""
    window: Any = None
    cost: Optional[float] = field(default=None, compare=False, hash=False)  # optional ordering hint

    def identity(self) -> Dict[str, Any]:
        return {
            "strategy_id": str(self.strategy_id),
            "spec_hash": str(self.spec_hash),
            "params": _normalize(self.params or {}),
            "coin": str(self.coin),
            "window": _normalize(self.window),
        }

    @property
    def job_id(self) -> str:
        return _sha1(_canonical(self.identity()))

    def to_dict(self) -> Dict[str, Any]:
        d = self.identity()
        d["job_id"] = self.job_id
        return d


def make_job_id(strategy_id: str, spec_hash: str, params: Mapping[str, Any], coin: str, window: Any) -> str:
    return Job(strategy_id, spec_hash, dict(params or {}), coin, window).job_id


def order_by_cost(jobs: Iterable[Job], cost_key: Union[Callable[[Job], float], Mapping[str, float], None] = None) -> List[Job]:
    """Return jobs sorted cheapest first (stable).

    ``cost_key`` may be a callable ``job -> number``, a mapping
    ``strategy_id -> number`` (unknown strategies sort last), or None to use
    ``job.cost`` (None sorts last). Daily strategies get low costs, the
    1m-based ST7 the highest.
    """
    jobs = list(jobs)
    if cost_key is None:
        key = lambda j: (j.cost is None, j.cost if j.cost is not None else 0.0)
    elif callable(cost_key):
        key = lambda j: (False, float(cost_key(j)))
    else:
        mapping = dict(cost_key)
        key = lambda j: (j.strategy_id not in mapping, float(mapping.get(j.strategy_id, 0.0)))
    return sorted(jobs, key=key)


# --------------------------------------------------------------------------- output files

def output_path(out_dir: str, job: Job) -> str:
    return os.path.join(out_dir, _safe_dirname(job.strategy_id), job.job_id + ".json")


def _atomic_write_json(path: str, data: Mapping[str, Any]) -> None:
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, sort_keys=True, default=str)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def build_record(job: Job, status: str, result: Any = None, error: Optional[str] = None,
                 attempts: int = 1, duration_s: float = 0.0) -> Dict[str, Any]:
    rec = job.to_dict()
    rec.update({
        "record_version": RECORD_VERSION,
        "status": status,
        "result": _normalize(result) if result is not None else None,
        "error": error,
        "attempts": int(attempts),
        "duration_s": round(float(duration_s), 6),
        "finished_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    })
    rec["content_hash"] = content_hash(rec)
    return rec


def read_valid_record(out_dir: str, job: Job) -> Optional[Dict[str, Any]]:
    """Return the record if the output file is complete and matches this job, else None."""
    path = output_path(out_dir, job)
    try:
        with open(path, "r", encoding="utf-8") as fh:
            rec = json.load(fh)
    except (OSError, ValueError):
        return None
    if not isinstance(rec, dict):
        return None
    if rec.get("job_id") != job.job_id or rec.get("spec_hash") != str(job.spec_hash):
        return None
    if rec.get("status") not in (STATUS_DONE, STATUS_FAILED):
        return None
    if rec.get("content_hash") != content_hash(rec):
        return None
    return rec


def job_status(out_dir: str, job: Job) -> Optional[str]:
    rec = read_valid_record(out_dir, job)
    return rec["status"] if rec else None


def _discard_invalid(out_dir: str, job: Job) -> None:
    path = output_path(out_dir, job)
    if os.path.exists(path) and read_valid_record(out_dir, job) is None:
        try:
            os.remove(path)
        except OSError:
            pass


# --------------------------------------------------------------------------- worker side

def _lower_priority() -> None:
    """Pool initializer: make this worker lower priority than the live scanner. Never raises."""
    try:
        if os.name == "nt":
            try:
                import psutil  # type: ignore
                psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
            except Exception:
                pass
        elif hasattr(os, "nice"):
            os.nice(10)
    except Exception:
        pass


def _run_one(fn: Callable[[Dict[str, Any]], Any], job_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Executed in the worker. Returns an outcome dict; never raises for fn errors."""
    t0 = time.monotonic()
    try:
        result = fn(job_dict)
        return {"ok": True, "result": result, "duration_s": time.monotonic() - t0}
    except BaseException as exc:  # noqa: BLE001 - one job must never kill the queue
        tb = traceback.format_exception(type(exc), exc, exc.__traceback__)
        summary = f"{type(exc).__name__}: {exc}"
        return {"ok": False, "error": summary, "trace": "".join(tb[-6:])[-2000:],
                "duration_s": time.monotonic() - t0}


# --------------------------------------------------------------------------- queue

class JobQueue:
    """Parallel, resumable job queue. See module docstring."""

    def __init__(self, out_dir: str, workers: Optional[int] = None, low_priority: bool = True,
                 retries: int = 1, backpressure: Optional[Callable[[], bool]] = None,
                 on_battery: Optional[Callable[[], bool]] = None, pause_s: float = 300.0,
                 log: Optional[Callable[[str], None]] = None, log_every_s: float = 180.0,
                 poll_s: float = 0.5):
        self.out_dir = os.path.abspath(out_dir)
        self.workers = max(1, int(workers)) if workers else max(1, (os.cpu_count() or 2) // 2)
        self.low_priority = bool(low_priority)
        self.retries = max(0, int(retries))
        self.backpressure = backpressure
        self.on_battery = on_battery
        self.pause_s = float(pause_s)
        self.log = log or (lambda msg: print(msg, flush=True))
        self.log_every_s = float(log_every_s)
        self.poll_s = float(poll_s)

        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._jobs: Dict[str, Job] = {}
        self._state: Dict[str, str] = {}  # job_id -> pending|running|done|failed
        self._durations: List[float] = []
        self._run_started: Optional[float] = None
        self._last_log = 0.0
        self.paused = False

    # ---- control
    def request_stop(self) -> None:
        """Finish running jobs, submit no more. A later run() resumes."""
        self._stop.set()

    @property
    def stop_requested(self) -> bool:
        return self._stop.is_set()

    # ---- inspection
    def pending_jobs(self, jobs: Iterable[Job], retry_failed: bool = False) -> List[Job]:
        out, seen = [], set()
        for j in jobs:
            if j.job_id in seen:
                continue
            seen.add(j.job_id)
            st = job_status(self.out_dir, j)
            if st == STATUS_DONE or (st == STATUS_FAILED and not retry_failed):
                continue
            out.append(j)
        return out

    def progress(self) -> Dict[str, Any]:
        with self._lock:
            per: Dict[str, Dict[str, int]] = {}
            totals = {"pending": 0, "running": 0, "done": 0, "failed": 0}
            for jid, st in self._state.items():
                sid = self._jobs[jid].strategy_id
                p = per.setdefault(sid, {"total": 0, "pending": 0, "running": 0, "done": 0, "failed": 0})
                p["total"] += 1
                p[st] += 1
                totals[st] += 1
            durations = list(self._durations)
        remaining = totals["pending"] + totals["running"]
        eta = None
        if durations:
            avg = sum(durations) / len(durations)
            eta = round(avg * remaining / max(1, self._effective_workers()), 1)
        elif remaining == 0:
            eta = 0.0
        return {
            "total": len(self._state),
            "done": totals["done"],
            "failed": totals["failed"],
            "running": totals["running"],
            "pending": totals["pending"],
            "paused": self.paused,
            "stop_requested": self._stop.is_set(),
            "per_strategy": per,
            "eta_s": eta,
        }

    def _effective_workers(self) -> int:
        if self.on_battery is not None:
            try:
                if self.on_battery():
                    return 1
            except Exception:
                pass
        return self.workers

    def _backpressure_on(self) -> bool:
        if self.backpressure is None:
            return False
        try:
            return bool(self.backpressure())
        except Exception:
            return False

    def _set(self, job_id: str, st: str) -> None:
        with self._lock:
            self._state[job_id] = st

    def _maybe_log(self, force: bool = False) -> None:
        now = time.monotonic()
        if not force and now - self._last_log < self.log_every_s:
            return
        self._last_log = now
        p = self.progress()
        eta = "?" if p["eta_s"] is None else f"{p['eta_s'] / 60:.1f}m"
        try:
            self.log(f"[job_queue] done {p['done']}/{p['total']} failed {p['failed']} running {p['running']} "
                     f"pending {p['pending']} eta {eta}{' PAUSED(backpressure)' if self.paused else ''}")
        except Exception:
            pass

    # ---- main loop
    def run(self, jobs: Iterable[Job], fn: Callable[[Dict[str, Any]], Any], retry_failed: bool = False,
            on_result: Optional[Callable[[Job, Dict[str, Any]], None]] = None) -> Dict[str, Any]:
        """Run all unfinished jobs; blocks until done or stopped. Returns progress().

        ``fn`` receives the job as a plain dict (strategy_id, spec_hash, params,
        coin, window, job_id) and must return a JSON-able dict. It must be a
        top-level importable function (Windows spawn).
        """
        self._stop.clear()
        self.paused = False
        all_jobs: List[Job] = []
        seen = set()
        for j in jobs:
            if j.job_id not in seen:
                seen.add(j.job_id)
                all_jobs.append(j)
        with self._lock:
            self._jobs = {j.job_id: j for j in all_jobs}
            self._state = {}
            self._durations = []
        queue: List[Job] = []
        for j in all_jobs:
            st = job_status(self.out_dir, j)
            if st == STATUS_DONE:
                self._set(j.job_id, "done")
            elif st == STATUS_FAILED and not retry_failed:
                self._set(j.job_id, "failed")
            else:
                _discard_invalid(self.out_dir, j)
                self._set(j.job_id, "pending")
                queue.append(j)
        self._run_started = time.monotonic()
        self._last_log = 0.0
        self._maybe_log(force=True)
        if not queue:
            return self.progress()

        attempts: Dict[str, int] = {}
        queue.reverse()  # pop() from the end keeps the caller's order
        inflight: Dict[cf.Future, Job] = {}
        pool = self._new_pool()
        try:
            while True:
                # submit
                pause_until = None
                while queue and not self._stop.is_set() and len(inflight) < self._effective_workers():
                    if self._backpressure_on():
                        pause_until = time.monotonic() + self.pause_s
                        if not self.paused:
                            self.paused = True
                            self._maybe_log(force=True)
                        break
                    if self.paused:
                        self.paused = False
                        self._maybe_log(force=True)
                    job = queue.pop()
                    attempts[job.job_id] = attempts.get(job.job_id, 0) + 1
                    try:
                        fut = pool.submit(_run_one, fn, job.to_dict())
                    except BrokenProcessPool:
                        queue.append(job)
                        attempts[job.job_id] -= 1
                        pool = self._rebuild(pool)
                        continue
                    inflight[fut] = job
                    self._set(job.job_id, "running")

                if not inflight:
                    if not queue or self._stop.is_set():
                        break
                    if pause_until is not None:
                        self._sleep_until(pause_until)
                    continue

                timeout = self.poll_s
                if pause_until is not None:
                    timeout = max(0.0, min(self.pause_s, pause_until - time.monotonic()))
                done, _ = cf.wait(list(inflight), timeout=timeout, return_when=cf.FIRST_COMPLETED)
                if pause_until is not None and not done:
                    # waited out the pause while workers ran; loop re-checks backpressure
                    pass
                broken = False
                for fut in done:
                    job = inflight.pop(fut)
                    try:
                        outcome = fut.result()
                    except BrokenProcessPool as exc:
                        broken = True
                        outcome = {"ok": False, "error": f"worker process died: {exc!r}", "duration_s": 0.0}
                    except Exception as exc:  # pickling errors etc.
                        outcome = {"ok": False, "error": f"{type(exc).__name__}: {exc}", "duration_s": 0.0}
                    self._handle_outcome(job, outcome, attempts, queue, on_result)
                if broken:
                    # every other in-flight future of a broken pool is lost too
                    for fut, job in list(inflight.items()):
                        inflight.pop(fut)
                        self._handle_outcome(job, {"ok": False, "error": "worker pool broke", "duration_s": 0.0},
                                             attempts, queue, on_result)
                    pool = self._rebuild(pool)
                self._maybe_log()
        finally:
            pool.shutdown(wait=True, cancel_futures=True)
            with self._lock:
                for jid, st in self._state.items():
                    if st == "running":
                        self._state[jid] = "pending"
            self.paused = False
            self._maybe_log(force=True)
        return self.progress()

    def _handle_outcome(self, job: Job, outcome: Dict[str, Any], attempts: Dict[str, int],
                        queue: List[Job], on_result) -> None:
        n = attempts.get(job.job_id, 1)
        if outcome.get("ok"):
            rec = build_record(job, STATUS_DONE, result=outcome.get("result"), attempts=n,
                               duration_s=outcome.get("duration_s", 0.0))
            try:
                _atomic_write_json(output_path(self.out_dir, job), rec)
            except Exception as exc:  # e.g. result not JSON-able / disk error
                outcome = {"ok": False, "error": f"could not write result: {type(exc).__name__}: {exc}"}
            else:
                self._set(job.job_id, "done")
                with self._lock:
                    self._durations.append(float(outcome.get("duration_s", 0.0)))
                self._notify(on_result, job, rec)
                return
        if n <= self.retries:
            self._set(job.job_id, "pending")
            queue.append(job)  # retried next
            return
        rec = build_record(job, STATUS_FAILED, error=str(outcome.get("error", "unknown error"))[:1000],
                           attempts=n, duration_s=outcome.get("duration_s", 0.0))
        if outcome.get("trace"):
            rec.pop("content_hash")
            rec["trace_tail"] = outcome["trace"]
            rec["content_hash"] = content_hash(rec)
        try:
            _atomic_write_json(output_path(self.out_dir, job), rec)
        except Exception:
            pass
        self._set(job.job_id, "failed")
        self._notify(on_result, job, rec)

    @staticmethod
    def _notify(cb, job, rec) -> None:
        if cb is None:
            return
        try:
            cb(job, rec)
        except Exception:
            pass

    def _new_pool(self) -> cf.ProcessPoolExecutor:
        init = _lower_priority if self.low_priority else None
        return cf.ProcessPoolExecutor(max_workers=self.workers, initializer=init)

    def _rebuild(self, pool: cf.ProcessPoolExecutor) -> cf.ProcessPoolExecutor:
        try:
            pool.shutdown(wait=False, cancel_futures=True)
        except Exception:
            pass
        return self._new_pool()

    def _sleep_until(self, deadline: float) -> None:
        while not self._stop.is_set():
            left = deadline - time.monotonic()
            if left <= 0:
                return
            self._stop.wait(min(left, 1.0))
