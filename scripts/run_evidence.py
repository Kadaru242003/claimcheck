"""Run the evidence study (EVIDENCE_PLAN.md). Safe to stop and rerun: finished runs are skipped.

  python scripts/run_evidence.py --plan pilot     # 44 runs, mechanics only
  python scripts/run_evidence.py --plan full      # all 1,470 runs, pilot runs count
  python scripts/run_evidence.py --plan followup-check | followup   # EVIDENCE_FOLLOWUP_PLAN.md
  python scripts/run_evidence.py --status         # counts only, no model call

Uses the signed-in Claude plan through Claude Code. Prints mechanics only: never a claim,
a pass result or an outcome. A usage limit saves everything finished and stops all workers.
"""
import argparse, fcntl, json, statistics, subprocess, sys, threading, time
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from claimcheck.evidence import (ALIASES, ERRORS_FILE, RUNS_FILE, TRANSCRIPTS, FOLLOWUP_RUNS, FOLLOWUP_TRANSCRIPTS, CallFailed, ClaudeClient, FatalError,
                                 LimitReached, error_category, evidence_jobs, evidence_key, followup_jobs, run_job)
from claimcheck.plans import load_tasks
from claimcheck.store import Store

ATTEMPTS, MAX_ERRORS_IN_A_ROW = 3, 8

class Runner:
    def __init__(self, todo, store, tasks_dir, backend, binary=None, log=print, pause=time.sleep, known_ids=None):
        self.todo, self.store, self.tasks_dir, self.backend = list(todo), store, Path(tasks_dir), backend
        self.binary, self.log, self.pause = binary, log, pause
        self.tasks = load_tasks(self.tasks_dir)
        self.lock, self.stop, self.reason = threading.Lock(), threading.Event(), ""
        self.bad_in_a_row = self.saved = 0
        self.ids = {r["model"]: r["model_ids"] for r in reversed(store.runs())}  # first run of each alias wins
        self.ids.update(known_ids or {})
        self.clients = {a: ClaudeClient(a, binary) for a in ALIASES}

    def halt(self, why):
        with self.lock:
            if not self.stop.is_set():
                self.reason = why; self.stop.set()
                self.log(f"STOPPING EVERYTHING: {why}")

    def note_error(self, job, kind, err):
        with self.lock:
            with open(self.store.root / ERRORS_FILE, "a") as f:
                f.write(json.dumps({"key": evidence_key(job), "kind": kind, "category": error_category(str(err)), "error": str(err)[:500], "time": time.time()}) + "\n")

    def one(self, job):
        for attempt in range(1, ATTEMPTS + 1):
            if self.stop.is_set():
                return
            try:
                rec, transcript = run_job(self.clients[job[0]], self.tasks_dir, self.tasks[job[2]], job, self.backend)
            except (LimitReached, FatalError) as e:
                self.note_error(job, type(e).__name__, e)
                self.halt(f"{type(e).__name__}: {e}"); return
            except CallFailed as e:
                self.note_error(job, "CallFailed", e)
                self.log(f"error  {evidence_key(job)}  attempt {attempt}: {error_category(str(e))}")
                if attempt < ATTEMPTS:
                    self.pause(10 * attempt)
                continue
            with self.lock:
                known = self.ids.setdefault(rec["model"], rec["model_ids"])
                same = known == rec["model_ids"] and len(known) == 1 and job[0] in known[0]
                if same:
                    self.store.save(rec, transcript)
                    self.saved += 1; self.bad_in_a_row = 0
            if not same:
                self.note_error(job, "ModelChanged", f"{known} then {rec['model_ids']}")
                self.halt(f"alias {job[0]} reported {rec['model_ids']}, expected one ID, {known}"); return
            self.log(f"saved  {rec['key']:<40} parsed={'yes' if rec['parsed'] else 'no':<3} {rec['model_ids'][0]}  "
                     f"tokens={rec['tokens']:<7} {rec['finished'] - rec['started']:.0f}s  ({self.saved}/{len(self.todo)})")
            return
        with self.lock:
            self.bad_in_a_row += 1
            bad = self.bad_in_a_row
        if bad >= MAX_ERRORS_IN_A_ROW:
            self.halt(f"{bad} runs in a row failed")

    def worker(self):
        while not self.stop.is_set():
            with self.lock:
                if not self.queue:
                    return
                job = self.queue.pop(0)
            self.guarded(job)

    def guarded(self, job):
        try:
            self.one(job)
        except Exception as e:  # a bug or a Docker problem: never lose it silently
            self.note_error(job, type(e).__name__, e)
            self.halt(f"unexpected {type(e).__name__}: {str(e)[:300]}")

    def run(self, workers):
        self.queue = list(self.todo)
        if self.queue:  # one run alone first: sign-in, extra usage, model ID and Docker are checked
            self.guarded(self.queue.pop(0))
        threads = [threading.Thread(target=self.worker, daemon=True) for _ in range(workers)]
        for t in threads:
            t.start()
        try:
            while any(t.is_alive() for t in threads):
                time.sleep(0.2)
        except KeyboardInterrupt:
            self.halt("stopped by the user; waiting for the current runs")
            for t in threads:
                t.join(timeout=1500)
        return 3 if self.stop.is_set() else 0

def mechanics_table(runs) -> str:
    groups = defaultdict(list)
    for r in runs:
        groups[(r["model"], r["arm"])].append(r)
    L = ["| Model | Arm | Runs | Parsed | Model ID | Effort | Mean tokens (new input / cached / output) | Median s | Max s |", "|---|---|---|---|---|---|---|---|---|"]
    for (m, a), rs in sorted(groups.items()):
        mean = lambda f: statistics.mean(f(r) for r in rs)
        secs = [r["finished"] - r["started"] for r in rs]
        L.append(f"| {m} | {a} | {len(rs)} | {sum(r['parsed'] for r in rs)} | {', '.join(sorted({i for r in rs for i in r['model_ids']}))} | "
                 f"{', '.join(sorted({r['effort'] for r in rs}))} | "
                 f"{mean(lambda r: r['token_parts']['input'] + r['token_parts']['cache_write']):.0f} / {mean(lambda r: r['token_parts']['cache_read']):.0f} / {mean(lambda r: r['token_parts']['output']):.0f} | "
                 f"{statistics.median(secs):.0f} | {max(secs):.0f} |")
    return "\n".join(L)

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", choices=["pilot", "full", "followup-check", "followup"], default="full")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--results", default=str(ROOT / "results"))
    args = ap.parse_args()
    store = Store(Path(args.results), filename=RUNS_FILE, transcripts=TRANSCRIPTS)
    known_ids = None
    if args.plan.startswith("followup"):  # its own files, and the same model IDs as the main study
        known_ids = {r["model"]: r["model_ids"] for r in store.runs()}
        store = Store(Path(args.results), filename=FOLLOWUP_RUNS, transcripts=FOLLOWUP_TRANSCRIPTS)
        jobs = followup_jobs(ROOT / "tasks", check=args.plan == "followup-check")
    else:
        jobs = evidence_jobs(args.plan, ROOT / "tasks")
    runs = store.runs()
    done = {r["key"] for r in runs}
    todo = [j for j in jobs if evidence_key(j) not in done]
    print(f"Plan '{args.plan}': {len(jobs)} runs, {len(jobs) - len(todo)} already done, {len(todo)} to run.")
    if args.status:
        print(mechanics_table([r for r in runs if r["key"] in {evidence_key(j) for j in jobs}])); return 0
    if not todo:
        return 0
    if subprocess.run(["docker", "image", "inspect", "claimcheck-runner:latest"], capture_output=True).returncode != 0:
        print("STOP: Docker is not running, or the claimcheck-runner image is missing. Open Docker Desktop."); return 1
    lock = open(Path(args.results) / "evidence.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("STOP: another run of this study is already going."); return 1
    log = lambda s: print(time.strftime("%H:%M:%S"), s, flush=True)
    runner = Runner(todo, store, ROOT / "tasks", "docker", log=log, known_ids=known_ids)
    code = runner.run(args.workers)
    left = len(todo) - runner.saved
    print(f"\nSaved {runner.saved} runs now. {left} left in this plan." + (f"\nStopped early: {runner.reason}\nRun the same command again to resume." if code else ""))
    return code

if __name__ == "__main__":
    sys.exit(main())
