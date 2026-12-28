"""Compare rebuilt reports with the published ones.   python scripts/compare_reports.py FOLDER

Compares every value in the three JSON reports and every line of the three Markdown reports in
FOLDER with those in evidence_data/. Only the October table is left out, because the raw October
results are not public. Lists every difference. Exit code: 0 if there is none, 1 if there is any.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
REPORTS = ("evidence_report", "evidence_exploratory", "evidence_followup")

def flat(v, path=""):
    if isinstance(v, (dict, list)) and v:
        for k, x in (v.items() if isinstance(v, dict) else enumerate(v)):
            yield from flat(x, f"{path}/{k}")
    else:
        yield path, v

def values(path: Path) -> dict:
    return {k: v for k, v in flat(json.loads(path.read_text())) if not re.match(r"/october(/|$)", k)}

def lines(path: Path) -> list[str]:
    return re.sub(r"## October 2026 runs.*?(?=\n## |\n_Generated|\Z)", "", path.read_text(), flags=re.S).split()

def main() -> int:
    new, old, total, bad = Path(sys.argv[1]), ROOT / "evidence_data", 0, []
    for name in REPORTS:
        a, b = values(old / f"{name}.json"), values(new / f"{name}.json")
        total += len(a)
        bad += [f"{name}{k}: published {a.get(k, 'missing')}, rebuilt {b.get(k, 'missing')}" for k in sorted(a.keys() | b.keys()) if k not in a or k not in b or a[k] != b[k]]
        if lines(old / f"{name}.md") != lines(new / f"{name}.md"):
            bad.append(f"{name}.md: the text differs")
    print(f"{total} published values compared, {len(bad)} differences")
    print("\n".join(bad))
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
