"""Tests for research.job_queue (MASTER_PLAN_V3 O1). Worker functions are top-level so they
pickle under the Windows spawn start method."""

import json
import os
import time
import uuid

from research.job_queue import (
    STATUS_DONE,
    STATUS_FAILED,
    Job,
    JobQueue,
    job_status,
    make_job_id,
    order_by_cost,
    output_path,
)


# ---------------------------------------------------------------- worker functions (top level)

def work(job):
    p = job["params"]
    os.makedirs(p["counter_dir"], exist_ok=True)
    with open(os.path.join(p["counter_dir"], f"{job['job_id']}_{uuid.uuid4().hex}.call"), "w") as fh:
        fh.write("1")
    if p.get("sleep"):
        time.sleep(p["sleep"])
    if p.get("crash"):
        raise ValueError("boom " + job["coin"])
    return {"value": p["x"] * 2, "coin": job["coin"]}


# ---------------------------------------------------------------- helpers

def calls(counter_dir, job=None):
    if not os.path.isdir(counter_dir):
        return 0
    names = os.listdir(counter_dir)
    if job is not None:
        names = [n for n in names if n.startswith(job.job_id + "_")]
    return len(names)


def make_jobs(counter_dir, n=4, strategy="ST1", spec="specA", **extra):
    return [Job(strategy, spec, {"x": i, "counter_dir": str(counter_dir), **extra}, f"COIN{i}", ["2024-01-01", "2024-06-30"])
            for i in range(n)]


def queue(tmp_path, **kw):
    kw.setdefault("workers", 2)
    kw.setdefault("log", lambda msg: None)
    kw.setdefault("poll_s", 0.05)
    return JobQueue(str(tmp_path / "out"), **kw)


# ---------------------------------------------------------------- tests

def test_job_id_deterministic_and_sensitive():
    a = make_job_id("ST1", "h1", {"b": 2, "a": 1}, "BTC", ("2024", "2025"))
    b = make_job_id("ST1", "h1", {"a": 1, "b": 2}, "BTC", ["2024", "2025"])
    assert a == b and len(a) == 40
    assert a != make_job_id("ST1", "h2", {"a": 1, "b": 2}, "BTC", ["2024", "2025"])
    assert a != make_job_id("ST1", "h1", {"a": 1, "b": 3}, "BTC", ["2024", "2025"])
    assert Job("ST1", "h1", {"a": 1, "b": 2}, "BTC", ["2024", "2025"]).job_id == a


def test_runs_all_then_second_run_skips(tmp_path):
    cdir = tmp_path / "calls"
    jobs = make_jobs(cdir, 5)
    q = queue(tmp_path)
    p = q.run(jobs, work)
    assert p["done"] == 5 and p["failed"] == 0 and p["running"] == 0 and p["total"] == 5
    for j in jobs:
        rec = json.load(open(output_path(q.out_dir, j)))
        assert rec["status"] == STATUS_DONE and rec["spec_hash"] == "specA"
        assert rec["result"]["value"] == j.params["x"] * 2 and rec["content_hash"]
    assert calls(cdir) == 5
    p2 = q.run(jobs, work)
    assert p2["done"] == 5 and calls(cdir) == 5  # fn not called again
    assert len(os.listdir(os.path.join(q.out_dir, "ST1"))) == 5  # no duplicate outputs / temp files


def test_corrupt_and_partial_outputs_rerun(tmp_path):
    cdir = tmp_path / "calls"
    jobs = make_jobs(cdir, 3)
    q = queue(tmp_path)
    q.run(jobs, work)
    # partial (truncated) file
    path0 = output_path(q.out_dir, jobs[0])
    text = open(path0).read()
    open(path0, "w").write(text[: len(text) // 2])
    # parses but tampered content -> content hash mismatch
    path1 = output_path(q.out_dir, jobs[1])
    rec = json.load(open(path1))
    rec["result"]["value"] = 999
    json.dump(rec, open(path1, "w"))
    assert job_status(q.out_dir, jobs[0]) is None and job_status(q.out_dir, jobs[1]) is None
    p = q.run(jobs, work)
    assert p["done"] == 3
    assert calls(cdir, jobs[0]) == 2 and calls(cdir, jobs[1]) == 2 and calls(cdir, jobs[2]) == 1
    assert json.load(open(path1))["result"]["value"] == 2


def test_changed_spec_hash_reruns(tmp_path):
    cdir = tmp_path / "calls"
    q = queue(tmp_path)
    old = make_jobs(cdir, 2, spec="specA")
    q.run(old, work)
    new = make_jobs(cdir, 2, spec="specB")
    assert {j.job_id for j in old}.isdisjoint({j.job_id for j in new})
    p = q.run(new, work)
    assert p["done"] == 2 and calls(cdir) == 4
    for j in new:
        assert json.load(open(output_path(q.out_dir, j)))["spec_hash"] == "specB"
    # a file at the right path whose spec_hash does not match is not accepted
    path = output_path(q.out_dir, new[0])
    rec = json.load(open(path))
    rec["spec_hash"] = "specA"
    json.dump(rec, open(path, "w"))
    assert job_status(q.out_dir, new[0]) is None


def test_crash_retried_once_then_failed_others_complete(tmp_path):
    cdir = tmp_path / "calls"
    jobs = make_jobs(cdir, 3)
    bad = Job("ST2", "specA", {"x": 9, "counter_dir": str(cdir), "crash": True}, "BAD", ["2024"])
    q = queue(tmp_path, retries=1)
    p = q.run(jobs + [bad], work)
    assert p["done"] == 3 and p["failed"] == 1 and p["total"] == 4
    assert calls(cdir, bad) == 2  # first attempt + one retry
    rec = json.load(open(output_path(q.out_dir, bad)))
    assert rec["status"] == STATUS_FAILED and "boom BAD" in rec["error"] and rec["attempts"] == 2
    assert p["per_strategy"]["ST1"]["done"] == 3 and p["per_strategy"]["ST2"]["failed"] == 1
    # FAILED_JOB is not re-run on resume by default, but can be
    q.run(jobs + [bad], work)
    assert calls(cdir, bad) == 2
    q.run(jobs + [bad], work, retry_failed=True)
    assert calls(cdir, bad) == 4


def test_request_stop_then_resume_no_duplicates_no_loss(tmp_path):
    cdir = tmp_path / "calls"
    jobs = make_jobs(cdir, 8, sleep=0.3)
    q = queue(tmp_path)
    seen = []

    def on_result(job, rec):
        seen.append(job.job_id)
        q.request_stop()

    p1 = q.run(jobs, work, on_result=on_result)
    assert p1["stop_requested"] and p1["running"] == 0
    assert 1 <= p1["done"] < 8 and p1["done"] + p1["pending"] == 8
    # every job that ran during the stopped run has its result on disk (running jobs finished)
    ran = {n.split("_")[0] for n in os.listdir(cdir)}
    assert all(job_status(q.out_dir, j) == STATUS_DONE for j in jobs if j.job_id in ran)
    p2 = q.run(jobs, work)
    assert p2["done"] == 8 and p2["failed"] == 0
    for j in jobs:
        assert calls(cdir, j) == 1  # each job executed exactly once overall
        assert job_status(q.out_dir, j) == STATUS_DONE


def test_backpressure_pauses_then_continues(tmp_path):
    cdir = tmp_path / "calls"
    jobs = make_jobs(cdir, 3)
    state = {"n": 0}

    def bp():
        state["n"] += 1
        return state["n"] <= 2  # busy for the first two checks

    logs = []
    q = queue(tmp_path, backpressure=bp, pause_s=0.3, log=logs.append)
    t0 = time.monotonic()
    p = q.run(jobs, work)
    assert time.monotonic() - t0 >= 0.6
    assert p["done"] == 3 and state["n"] >= 3
    assert any("PAUSED" in m for m in logs)


def test_on_battery_uses_one_worker_and_progress(tmp_path):
    cdir = tmp_path / "calls"
    jobs = make_jobs(cdir, 3)
    q = queue(tmp_path, on_battery=lambda: True)
    assert q._effective_workers() == 1
    p = q.run(jobs, work)
    assert p["done"] == 3 and p["pending"] == 0 and p["eta_s"] == 0.0
    assert p["per_strategy"] == {"ST1": {"total": 3, "pending": 0, "running": 0, "done": 3, "failed": 0}}


def test_default_workers_and_order_by_cost():
    q = JobQueue("unused_dir_never_created", log=lambda m: None)
    assert q.workers == max(1, (os.cpu_count() or 2) // 2)
    jobs = [Job("ST7", "h", {}, "BTC", None), Job("ST1", "h", {}, "BTC", None), Job("ST3", "h", {}, "BTC", None)]
    ordered = order_by_cost(jobs, {"ST1": 1, "ST3": 2, "ST7": 100})
    assert [j.strategy_id for j in ordered] == ["ST1", "ST3", "ST7"]
    ordered = order_by_cost(jobs, lambda j: -int(j.strategy_id[2:]))
    assert [j.strategy_id for j in ordered] == ["ST7", "ST3", "ST1"]
