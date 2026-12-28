"""Run the planned analysis of the evidence study.   python scripts/analyze_evidence.py

Writes results/evidence_report.md and results/evidence_report.json. Refuses to run until all
1,470 runs are saved, so no outcome is seen early.

  --allow-missing "reason"   only when the run has ended for good with runs missing
  --mock FOLDER              read made-up data from FOLDER; every output is labeled as mock
"""
import argparse, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from claimcheck.evidence import ERRORS_FILE, RUNS_FILE, TRANSCRIPTS, evidence_jobs, evidence_key
from claimcheck.evidence_analysis import analyze, prepare, report, to_json
from claimcheck.store import Store

def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-missing", default="")
    ap.add_argument("--mock", default="")
    ap.add_argument("--data", default=str(ROOT / "results"), help="folder with the runs; outputs go there too")
    args = ap.parse_args(argv)
    folder = Path(args.mock) if args.mock else Path(args.data)
    runs = Store(folder, filename=RUNS_FILE, transcripts=TRANSCRIPTS).runs()
    planned = [evidence_key(j) for j in evidence_jobs("full", ROOT / "tasks")]
    missing = set(planned) - {r["key"] for r in prepare(runs)}
    if missing and not args.allow_missing:
        print(f"Refusing: {len(missing)} of {len(planned)} planned runs are not finished, so no outcome is shown."); return 1
    epath = folder / ERRORS_FILE
    errors = [json.loads(l) for l in epath.read_text().splitlines()] if epath.exists() else []
    october = Store(Path(args.data)).runs() if (Path(args.data) / "runs.jsonl").exists() else []
    res = analyze(runs, october, planned, errors)
    name = "MOCK_evidence_report" if args.mock else "evidence_report"
    (folder / f"{name}.md").write_text(report(res, bool(args.mock), args.allow_missing))
    (folder / f"{name}.json").write_text(to_json({"mock": bool(args.mock), **res}))
    print(f"Wrote {folder / name}.md and .json")
    return 0

if __name__ == "__main__":
    sys.exit(main())
