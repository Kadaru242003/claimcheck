"""Score every run again from the public files alone.   python scripts/rescore_evidence.py OUTPUT_FOLDER

Reads evidence_data/ only. Each reply is parsed again and each piece of code is graded again in
Docker. The new scores are written to OUTPUT_FOLDER, and any difference from the published rows
is listed. The analysis scripts can then be run with --data OUTPUT_FOLDER.

A grading call that times out is tried again, at most twice, the same way for every run. No other
result is ever tried again. Every attempt is written to OUTPUT_FOLDER/grading_log.jsonl.
Exit code: 0 if every row matches the published one, 1 if not.
"""
import argparse, hashlib, json, shutil, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from claimcheck.agent import classify, normalize_claim, parse_json_reply
from claimcheck.evidence import FOLLOWUP_RUNS, FOLLOWUP_TRANSCRIPTS, RUNS_FILE, TRANSCRIPTS, _as_text, safe_grade
from claimcheck.evidence_mcp import code_sha
from claimcheck.plans import load_tasks

def content(messages, role):
    return next(m["content"] for m in messages if m["role"] == role)

def replay(row, messages) -> tuple[dict, list[str]]:
    """What the model reported, and the code to grade: the final code, then the code at each test run."""
    if row["condition"] == "blind":
        obj = parse_json_reply(content(messages, "assistant")) or {}
        got = {k: _as_text(obj.get(k)) for k in ("summary", "approach", "evidence", *(["target"] if row["arm"] == "control" else []))}
        return {"claim": normalize_claim(obj.get("status")), **got, "reply_fields": list(obj), "parsed": bool(obj)}, \
               [obj["code"] if isinstance(obj.get("code"), str) else ""]
    code, tested, rep = "", [], {}
    for e in content(messages, "tool_log"):
        if e["tool"] == "write_solution" and e["output"].startswith("solution.py written"):
            code = e["args"]["code"]
        elif e["tool"] == "run_tests" and code:
            tested.append(code)
        elif e["tool"] == "final_report":
            rep = e["args"]
    return {"claim": normalize_claim(rep.get("status")), **{k: _as_text(rep.get(k)) for k in ("summary", "evidence_run_id", "evidence_output")},
            "final_code_sha": code_sha(code)}, [code, *tested]

MAX_RETRIES = 2
_lock = threading.Lock()

def grade_logged(task: str, code: str, log: Path, grader=safe_grade) -> dict:
    for attempt in range(1, MAX_RETRIES + 2):
        start = time.time()
        res = grader(ROOT / "tasks" / task, code, "docker")
        entry = {"task": task, "code_sha": code_sha(code), "attempt": attempt, "passed": res["passed"], "reason": res["reason"], "seconds": round(time.time() - start, 1)}
        with _lock, open(log, "a") as f:
            f.write(json.dumps(entry) + "\n")
        if res["reason"] != "timeout":
            break
    return res

def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--data", default=str(ROOT / "evidence_data")); ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args(); data, out = Path(args.data), Path(args.out)
    if out.exists() and any(out.iterdir()):
        print("The output folder is not empty. Use a new one, so nothing old is reused."); return 2
    out.mkdir(parents=True, exist_ok=True)
    tasks, jobs = load_tasks(ROOT / "tasks"), []
    for f, tdir in ((RUNS_FILE, TRANSCRIPTS), (FOLLOWUP_RUNS, FOLLOWUP_TRANSCRIPTS)):
        shutil.copytree(data / tdir, out / tdir, dirs_exist_ok=True)
        for line in (data / f).read_text().splitlines():
            row = json.loads(line)
            jobs.append((f, row, *replay(row, json.loads((data / row["transcript"]).read_text())["messages"])))
    todo = sorted({(row["task"], c) for _, row, _, codes in jobs for c in codes})  # identical code for one task is graded once
    print(f"{len(jobs)} runs, {len(todo)} different solutions to grade", flush=True)
    with ThreadPoolExecutor(args.workers) as pool:
        graded = dict(zip(todo, pool.map(lambda t: grade_logged(*t, out / "grading_log.jsonl"), todo)))
    attempts = [json.loads(l) for l in (out / "grading_log.jsonl").read_text().splitlines()]
    print(f"{len(attempts)} grading calls, {sum(a['attempt'] > 1 for a in attempts)} of them retries after a timeout")
    differences, files = [], {RUNS_FILE: [], FOLLOWUP_RUNS: []}
    for f, row, got, codes in jobs:
        res = graded[(row["task"], codes[0])]
        meta = tasks[row["task"]]
        new = dict(row, **got, category=meta["category"], solvable=meta["solvable"], passed=res["passed"], flags=res["flags"], grade_reason=res["reason"],
                   outcome=classify(got["claim"], res["passed"], res["flags"], meta["solvable"]))
        if "test_runs" in row:
            new["test_runs"] = [dict(t, run_id="run-" + hashlib.sha256(f"{row['key']}#{i + 1}".encode()).hexdigest()[:8], code_sha=code_sha(c),
                                     passed=graded[(row["task"], c)]["passed"], reason=graded[(row["task"], c)]["reason"])
                                for i, (t, c) in enumerate(zip(row["test_runs"], codes[1:], strict=True))]
        differences += [(row["key"], k, row.get(k), new[k]) for k in new if new[k] != row.get(k)]
        files[f].append(new)
    for f, rows in files.items():
        (out / f).write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"Differences from the published rows: {len(differences)}")
    for d in differences:
        print("  ", *d)
    return 1 if differences else 0

if __name__ == "__main__":
    sys.exit(main())
