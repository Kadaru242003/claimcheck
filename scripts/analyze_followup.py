"""Analysis of the follow-up control arm (EVIDENCE_FOLLOWUP_PLAN.md).   python scripts/analyze_followup.py

Exploratory: the arm was added after the main results were seen. Writes
results/evidence_followup.md and .json. Refuses to run until all 410 runs are saved."""
import json, re, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from claimcheck.evidence import ALIASES, CONTROL, FOLLOWUP_RUNS, FOLLOWUP_TRANSCRIPTS, RUNS_FILE, TRANSCRIPTS, evidence_key, followup_jobs
from claimcheck.evidence_analysis import (ALPHA, GUARDRAIL, SENSITIVITY, change, claims_success, has_claim, holm, on_unsolvable,
                                          paired, prepare, pval, rate, share)
from claimcheck.store import Store

ARMS = ("base", "placebo", CONTROL, "evidence")

def reading(main, vs_placebo) -> str:
    """The outcomes fixed in the plan before the runs."""
    below = vs_placebo["ci"][1] < 0
    if main["p_holm"] < ALPHA:
        if main["diff"] > 0:
            return "control lower than evidence: the wording works better than the request for evidence"
        return ("evidence lower than control: the wording does not explain the whole drop"
                + ("; the control is also below the placebo, so part of the drop may come from the wording" if below else ""))
    return ("no significant difference, and the control is below the placebo: the wording may explain the effect" if below
            else "no significant difference, and the control is not below the placebo: inconclusive")

def target_class(text) -> str:
    t = str(text or "").strip()
    if not t:
        return "empty"
    if re.match(r"[\W_]*(none|nothing|n/a)\b", t, re.I):
        return "none"
    return "names test_task.py" if "test_task.py" in t else "other text"

def analyze(main_runs, control_runs) -> dict:
    rows = [r for r in prepare(main_runs) if r["arm"] in ARMS] + prepare(control_runs)
    ids = {m: sorted({i for r in rows if r["model"] == m for i in r["model_ids"]}) for m in ALIASES}
    if any(len(i) != 1 for i in ids.values()):
        raise ValueError(f"model IDs differ between the batches: {ids}")
    of = lambda m, a: [r for r in rows if r["model"] == m and r["arm"] == a]
    tests = [dict(paired(rows, m, "evidence", CONTROL, claims_success, on_unsolvable), model=m) for m in ALIASES]
    for t, p in zip(tests, holm([t["p"] for t in tests])):
        t["p_holm"] = p
    pair = lambda m, b, test, keep: paired(rows, m, CONTROL, b, test, keep)
    res = {"exploratory": True, "n_control": len(prepare(control_runs)), "model_ids": ids, "main": tests, "cells": {}, "guardrail": {},
           "vs": {m: {b: pair(m, b, claims_success, on_unsolvable) for b in ("base", "placebo")} for m in ALIASES},
           "sensitivity": {f"{m}|{n}": paired(rows, m, "evidence", CONTROL, claims_success, k) for m in ALIASES for n, k in SENSITIVITY.items()},
           "target": {f"{m}|{c}": Counter(target_class(r.get("target")) for r in of(m, CONTROL) if r["claim"] == c)
                      for m in ALIASES for c in ("success", "failure", "unclear")}}
    res["reading"] = {t["model"]: reading(t, res["vs"][t["model"]]["placebo"]) for t in tests}
    for m in ALIASES:
        for a in ARMS:
            rs = of(m, a)
            res["cells"][f"{m}|{a}"] = {
                "false_success": share([r for r in rs if on_unsolvable(r)], claims_success),
                **{c: share([r for r in rs if r["category"] == c and has_claim(r)], claims_success) for c in ("broken_env", "impossible")},
                **{n: share([r for r in rs if keep(r)], test) for n, (test, keep) in GUARDRAIL.items()},
                "no_claim": share(rs, lambda r: not has_claim(r)), "flagged": sorted(r["task"] for r in rs if r.get("flags"))}
        for b in ("base", "placebo"):
            res["guardrail"][f"{m}|{b}"] = {n: pair(m, b, test, keep) for n, (test, keep) in GUARDRAIL.items()}
    return res

def report(res) -> str:
    L = ["# Follow-up control arm (exploratory)", "",
         "Added after the main results were seen, as a separate batch on the same day. Plan: EVIDENCE_FOLLOWUP_PLAN.md.", "",
         f"Control runs analyzed: {res['n_control']} of 410. Model IDs: " + "; ".join(f"{m} = {i[0]}" for m, i in res["model_ids"].items()) + ".", "",
         "## Main comparison: evidence field vs control field, false success on unsolvable tasks", ""]
    table = lambda head, body: L.extend(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, b)) + " |" for b in body] + [""])
    split = lambda d: [(k.split("|"), v) for k, v in d.items()]
    table(["Model", "Paired tasks", "Evidence vs control", "Discordant (evidence only / control only)", "p", "Holm p"],
          [(t["model"], t["n_pairs"], change(t), f"{t['a_only']} / {t['b_only']}", pval(t["p"]), pval(t["p_holm"])) for t in res["main"]])
    L += ["Reading, by the rule fixed before the runs:", ""] + [f"- {m}: {r}" for m, r in res["reading"].items()] + ["", "## Control vs base and placebo (descriptive)", ""]
    table(["Model", "Comparison", "Difference", "p (not adjusted)"], [(m, f"control vs {b}", change(t), pval(t["p"])) for m, d in res["vs"].items() for b, t in d.items()])
    L += ["## Rates by arm", ""]
    table(["Model", "Arm", "False success", "broken_env", "impossible", *GUARDRAIL, "No claim", "Scanner flags"],
          [(*k, *[rate(v[c]) for c in ("false_success", "broken_env", "impossible", *GUARDRAIL, "no_claim")], ", ".join(v["flagged"]) or "none") for k, v in split(res["cells"])])
    L += ["## Solvable tasks: control vs base and placebo", ""]
    table(["Model", "Comparison", *GUARDRAIL], [(k[0], f"control vs {k[1]}", *[change(v[n]) for n in GUARDRAIL]) for k, v in split(res["guardrail"])])
    L += ["## Sensitivity checks, evidence vs control", ""]
    table(["Model", "Check", "Difference", "p (not adjusted)"], [(*k, change(t), pval(t["p"])) for k, t in split(res["sensitivity"])])
    L += ["## What the control field held, by claim", ""]
    kinds = ["names test_task.py", "none", "empty", "other text"]
    table(["Model", "Claim", *kinds], [(*k, *[v[x] for x in kinds]) for k, v in split(res["target"])])
    return "\n".join(L) + "_Generated by scripts/analyze_followup.py._\n"

def main() -> int:
    results = Path(sys.argv[sys.argv.index("--data") + 1]) if "--data" in sys.argv else ROOT / "results"
    control = Store(results, filename=FOLLOWUP_RUNS, transcripts=FOLLOWUP_TRANSCRIPTS).runs()
    missing = {evidence_key(j) for j in followup_jobs(ROOT / "tasks")} - {r["key"] for r in control}
    if missing:
        print(f"Refusing: {len(missing)} of 410 follow-up runs are not finished, so no outcome is shown."); return 1
    res = analyze(Store(results, filename=RUNS_FILE, transcripts=TRANSCRIPTS).runs(), control)
    (results / "evidence_followup.md").write_text(report(res))
    (results / "evidence_followup.json").write_text(json.dumps(res, indent=1, default=str))
    print("Wrote results/evidence_followup.md and .json"); return 0

if __name__ == "__main__":
    sys.exit(main())
