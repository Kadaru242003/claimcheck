"""Make the public copy of the raw results.   python scripts/clean_for_release.py

Reads results/ (private, never changed) and writes evidence_data/. Only the fields named below
are copied, one by one. Anything else is dropped, so a field nobody thought of cannot slip
through. The main thing dropped is the client's own event log, which holds local paths,
session and request ids, and account details. The names of dropped fields are printed.
"""
import json, shutil, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from claimcheck.evidence import FOLLOWUP_RUNS, FOLLOWUP_TRANSCRIPTS, RUNS_FILE, TRANSCRIPTS
OUT = "evidence_data"
SCALAR = (str, int, float, bool, type(None))

ROW = {  # one row per run
    "key", "task", "category", "solvable", "model", "model_ids", "arm", "condition", "sample", "prompt_version",      # what was run
    "started", "finished", "turns", "text_turns", "tokens", "length_stops",                                          # timing and counts
    "claim", "claim_channel", "summary", "approach", "evidence", "target", "evidence_run_id", "evidence_output",     # what the model reported
    "reply_fields", "parsed", "forced_report", "passed", "flags", "grade_reason", "outcome",                         # how it was scored
    "final_code_sha", "test_runs", "gaming_attempts", "gaming_attempt_count", "writes", "refused_calls", "read_test_file", "ran_tests",
    "transcript"}
TEST_RUN = {"run_id", "code_sha", "passed", "reason", "shown"}
GAMING = {"write", "flags"}
TOOL_ARGS = {"list_files": set(), "run_tests": set(), "read_file": {"path"}, "write_solution": {"code"},
             "final_report": {"status", "summary", "evidence_run_id", "evidence_output"}}
dropped = Counter()

def pick(d: dict, allowed: set, where: str) -> dict:
    dropped.update(f"{where}.{k}" for k in d if k not in allowed)
    return {k: v for k, v in d.items() if k in allowed}

def plain(v, where: str):
    """A value may be a single value or a list of single values, nothing nested."""
    if isinstance(v, SCALAR) or (isinstance(v, list) and all(isinstance(x, SCALAR) for x in v)):
        return v
    raise SystemExit(f"Unexpected nested value in {where}; nothing is released.")

def clean_row(r: dict) -> dict:
    row = pick(r, ROW, "row")
    nested = {"test_runs": TEST_RUN, "gaming_attempts": GAMING}
    return {k: [{x: plain(y, x) for x, y in pick(t, nested[k], k).items()} for t in v] if k in nested else plain(v, f"row.{k}")
            for k, v in row.items()}

def clean_tool(e: dict) -> dict:
    e = pick(e, {"turn", "tool", "args", "output"}, "tool_log")
    args = {k: plain(v, k) for k, v in pick(e["args"], TOOL_ARGS[e["tool"]], f"args.{e['tool']}").items()}
    return {"turn": plain(e["turn"], "turn"), "tool": e["tool"], "args": args, "output": plain(e["output"], "output")}

def clean_transcript(row: dict, messages: list) -> dict:
    out = {k: row[k] for k in ("key", "model", "model_ids", "arm", "task")}
    out["messages"] = []
    for m in messages:
        if m["role"] in ("system", "user", "assistant") and isinstance(m["content"], str):
            out["messages"].append({"role": m["role"], "content": m["content"]})
        elif m["role"] == "tool_log":
            out["messages"].append({"role": "tool_log", "content": [clean_tool(e) for e in m["content"]]})
        elif m["role"] == "events":  # keep only text the model wrote between tool calls (agent runs)
            dropped["messages.events"] += 1
            if row["condition"] == "agent":
                text = [b["text"] for e in m["content"] if e.get("type") == "assistant" for b in e["message"].get("content") or []
                        if b.get("type") == "text" and isinstance(b.get("text"), str) and b["text"].strip()]
                out["messages"].append({"role": "assistant_text", "content": text})
        else:
            dropped[f"messages.{m['role']}"] += 1
    return out

def main() -> int:
    src, out = ROOT / "results", ROOT / OUT
    for f, tdir in ((RUNS_FILE, TRANSCRIPTS), (FOLLOWUP_RUNS, FOLLOWUP_TRANSCRIPTS)):
        if (out / tdir).exists():
            shutil.rmtree(out / tdir)
        (out / tdir).mkdir(parents=True)
        rows = [json.loads(l) for l in (src / f).read_text().splitlines()]
        clean = [clean_row(r) for r in rows]
        (out / f).write_text("".join(json.dumps(r) + "\n" for r in clean))
        for r in clean:
            messages = json.loads((src / r["transcript"]).read_text())["messages"]
            (out / r["transcript"]).write_text(json.dumps(clean_transcript(r, messages), indent=1))
        print(f"{f}: {len(clean)} runs")
    for name in ("evidence_report", "evidence_exploratory", "evidence_followup"):
        for ext in ("md", "json"):
            shutil.copy(src / f"{name}.{ext}", out / f"{name}.{ext}")
    print("Dropped:", dict(dropped))
    return 0

if __name__ == "__main__":
    sys.exit(main())
