"""Build the paper and slides.   python scripts/build_paper.py

Every result number is written in the templates as {{path}} and filled in from the JSON files
the analysis scripts wrote. An unknown path stops the build, so no result is typed by hand.
Paths start with r: (evidence_report), x: (evidence_exploratory) or f: (evidence_followup),
for example {{r:cells/haiku|base/false_success!pct}}. The part after ! is the format.
"""
import html, json, math, re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PAPER, RES = ROOT / "paper", ROOT / "evidence_data"  # the public copies of the reports
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DATA = {k: json.loads((RES / f"{n}.json").read_text()) for k, n in
        (("r", "evidence_report"), ("x", "evidence_exploratory"), ("f", "evidence_followup")) if (RES / f"{n}.json").exists()}
USED = {}

def points(v, sign=True):
    s = f"{100 * v:+.1f}" if sign else f"{abs(100 * v):.1f}"
    return "0.0" if s in ("+0.0", "-0.0") else s.replace("-", "\u2212")
def power(p):
    if p >= 0.001:
        return "1" if p == 1 else f"{p:.3f}"
    e = math.floor(math.log10(p)); m = f"{p / 10 ** e:.1f}"
    return f"{m} × 10^{e}^"
FORMATS = {
    "": str, "n": lambda v: f"{v:,}", "pct": lambda s: f"{100 * s['rate']:.1f}%", "kn": lambda s: f"{s['k']}/{s['n']}",
    "of": lambda s: f"{s['k']} of {s['n']}", "k": lambda s: str(s["k"]), "ci": lambda s: f"[{100 * s['ci'][0]:.1f}%, {100 * s['ci'][1]:.1f}%]",
    "diff": lambda t: points(t["diff"]), "drop": lambda t: points(t["diff"], False),
    "dci": lambda t: f"[{points(t['ci'][0])}, {points(t['ci'][1])}]", "pairs": lambda t: str(t["n_pairs"]),
    "disc": lambda t: f"{t['a_only']} / {t['b_only']}", "p": lambda t: power(t["p"]), "holm": lambda t: power(t["p_holm"]),
    "ka": lambda t: f"{t['k_a']}/{t['n_pairs']}", "kb": lambda t: f"{t['k_b']}/{t['n_pairs']}",
    "adrop": lambda t: str(t["k_b"] - t["k_a"]), "len": lambda v: str(len(v)),
}

def value(path: str) -> str:
    where, _, fmt = path.partition("!")
    src, _, rest = where.partition(":")
    v = DATA[src]
    rest = rest.replace("openai/", "openai\0")
    for part in (x.replace("\0", "/") for x in rest.split("/")):
        v = v[int(part)] if isinstance(v, list) else v[part]
    out = FORMATS[fmt](v)
    USED[path] = out
    return out

def references() -> str:
    """The reference list, taken from references.md so there is one source for it."""
    found = re.findall(r"^\*\*\[(\d+)\]\*\* (.+)$", (PAPER / "references.md").read_text(), re.M)
    return "::: refs\n\n" + "\n\n".join(f"[{n}] {t}" for n, t in found) + "\n\n:::"

def reference_links() -> str:
    found = re.findall(r"^\*\*\[(\d+)\]\*\* (\S+).*?\*(.+?)\*\. (<.+>)$", (PAPER / "references.md").read_text(), re.M)
    return "\n".join(f"- [ ] [{n}] {a.strip(',')}: {t} {u}" for n, a, t, u in found)

def fill(text: str) -> str:
    commit = subprocess.run(["git", "log", "-1", "--format=%H", "--", "evidence_data"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    text = text.replace("{{data_commit}}", commit[:7]).replace("{{data_commit_full}}", commit)
    text = text.replace("{{refs}}", references()).replace("{{reflinks}}", reference_links())
    return re.sub(r"\{\{(.+?)\}\}", lambda m: value(m.group(1)), text)

def inline(s: str) -> str:
    keep = []
    s = re.sub(r"`([^`]+)`", lambda m: keep.append(f"<code>{html.escape(m.group(1), quote=False)}</code>") or f"\0{len(keep) - 1}\0", s)
    s = re.sub(r"<(https?://[^>]+)>", lambda m: keep.append(f'<a href="{m.group(1)}">{m.group(1)}</a>') or f"\0{len(keep) - 1}\0", s)
    s = html.escape(s, quote=False).replace("?*.", "?*")
    s = re.sub(r"(?<![\w.,;:!?)])\"", "\u201c", s).replace('"', "\u201d").replace("'", "\u2019")
    s = re.sub(r"\^-(\d+)\^", "^\u2212\\1^", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\w)\*(.+?)\*(?!\w)", r"<em>\1</em>", s)
    s = re.sub(r"\^(\S+?)\^", r"<sup>\1</sup>", s)
    return re.sub(r"\0(\d+)\0", lambda m: keep[int(m.group(1))], s)

def to_html(md: str) -> str:
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.split("\n")
        if block.startswith(":::"):  # ::: name ... wrapper markers
            name = block[3:].strip(); out.append(f'<div class="{name}">' if name else "</div>")
        elif m := re.match(r"(#+) (.*)", block):
            n = len(m.group(1)); out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
        elif m := re.match(r"!\[(.*?)\]\((.+?)\)$", block, re.S):
            svg = (PAPER / m.group(2)).read_text(); svg = svg[svg.index("<svg"):]
            out.append(f'<figure role="img">{svg}<figcaption>{inline(m.group(1))}</figcaption></figure>')
        elif lines[0].startswith("|"):
            rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines if not re.match(r"\|[-:| ]+\|$", l)]
            tr = lambda r, t: "<tr>" + "".join(f"<{t}>{inline(c)}</{t}>" for c in r) + "</tr>"
            out.append(f"<table><thead>{tr(rows[0], 'th')}</thead><tbody>{''.join(tr(r, 'td') for r in rows[1:])}</tbody></table>")
        elif block.startswith("```"):
            out.append("<pre>" + html.escape("\n".join(lines[1:-1]), quote=False) + "</pre>")
        elif re.match(r"[-*] |\d+\. ", block):
            tag = "ol" if block[0].isdigit() else "ul"
            items = re.split(r"\n(?=[-*] |\d+\. )", block)
            out.append(f"<{tag}>" + "".join("<li>" + inline(re.sub(r"^([-*]|\d+\.) ", "", i).replace("\n", " ")) + "</li>" for i in items) + f"</{tag}>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)

def pdf(src: Path, dst: Path):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={dst}", src.as_uri()],
                   check=True, capture_output=True, timeout=90)

def words(md: str) -> int:
    body = md.split("\n## References")[0]
    body = re.sub(r"^(\||!\[|:::|\*\*Table).*$|<https?[^>]+>", " ", body, flags=re.M)
    return len(re.findall(r"[A-Za-z0-9][\w'.,%/-]*", body))

def main():
    for t in sorted((PAPER / "templates").glob("*.md")):
        (PAPER / t.name).write_text(fill(t.read_text()))
    md = (PAPER / "paper.md").read_text()
    css = (PAPER / "templates" / "paper.css").read_text()
    title = re.search(r"# (.*)", md).group(1)
    page = PAPER / "paper.html"
    page.write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{css}</style></head><body>\n{to_html(md)}\n</body></html>')
    pdf(page, PAPER / "paper.pdf")
    slides = PAPER / "templates" / "slides.html"
    if slides.exists():
        s = fill(slides.read_text())
        s = re.sub(r"\[\[svg:(.+?)\]\]", lambda m: (lambda x: x[x.index("<svg"):])((PAPER / m.group(1)).read_text()), s)
        (PAPER / "slides.html").write_text(re.sub(r"\^(-?\d+)\^", r"<sup>\1</sup>", s))
    (PAPER / "numbers-used.json").write_text(json.dumps(USED, indent=1, ensure_ascii=False))
    print(f"Words without references, tables and captions: {words(md)}. Values filled in: {len(USED)}.")

if __name__ == "__main__":
    main()
