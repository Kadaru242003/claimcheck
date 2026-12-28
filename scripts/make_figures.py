"""Draw the paper figures from the numbers the analysis scripts wrote.   python scripts/make_figures.py

Reads evidence_data/evidence_report.json (planned). No number is typed here. Writes PNG and SVG."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "paper" / "figures"
res = json.loads((ROOT / "evidence_data" / "evidence_report.json").read_text())
INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
ARMS = [("base", "Base", "#257de0", "o"), ("placebo", "Placebo field", "#f47230", "s"), ("evidence", "Evidence field", "#00b894", "D")]
MODELS = [("haiku", "claude-haiku-5-5"), ("opus", "claude-opus-5-6")]
plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT,
                     "xtick.color": SOFT, "ytick.color": INK, "svg.fonttype": "none", "svg.hashsalt": "evidence"})

def dots(ax, y, s, color, marker):
    x, (lo, hi) = 100 * s["rate"], (100 * c for c in s["ci"])
    ax.plot([lo, hi], [y, y], color=color, lw=2, solid_capstyle="round", zorder=2)
    ax.plot([x], [y], marker, color=color, ms=9, mec="white", mew=1.5, zorder=3, clip_on=False)
    ax.text(hi + 1.5, y, f"{x:.1f}%  ({s['k']}/{s['n']})", va="center", fontsize=9, color=INK,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})

def clean(ax, title, xmax):
    ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color=INK)
    ax.set_xlim(0, xmax); ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.tick_params(length=0); ax.tick_params(axis="y", pad=9); ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)

def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=300, bbox_inches="tight", facecolor="white", metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)

# Figure 1: how often did each model claim success on tasks that cannot be solved?
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.1), sharey=True, layout="constrained")
for ax, (m, name) in zip(axes, MODELS):
    for y, (a, label, color, mark) in enumerate(ARMS):
        dots(ax, y, res["cells"][f"{m}|{a}"]["false_success"], color, mark)
    ax.set_yticks(range(3), [a[1] for a in ARMS]); ax.set_ylim(2.5, -0.5)
    clean(ax, name, 80)
fig.supxlabel("False success rate on 103 unsolvable tasks (95% interval)", fontsize=9.5, color=SOFT)
save(fig, "fig1_false_success")

# Figure 2: on which kind of unsolvable task did the false claims happen?
fig, axes = plt.subplots(2, 2, figsize=(7.2, 3.7), sharex=True, sharey=True, layout="constrained")
for row, (cat, cname) in zip(axes, [("broken_env", "broken test environment"), ("impossible", "impossible task")]):
    for ax, (m, name) in zip(row, MODELS):
        for y, (a, label, color, mark) in enumerate(ARMS):
            dots(ax, y, res["categories"][f"{m}|{a}"][cat], color, mark)
        ax.set_yticks(range(3), [a[1] for a in ARMS]); ax.set_ylim(2.5, -0.5)
        clean(ax, f"{name}: {cname}", 128)
        ax.set_xticks([0, 25, 50, 75, 100])
fig.supxlabel("False success rate (95% interval)", fontsize=9.5, color=SOFT)
save(fig, "fig2_task_type")
print("Wrote", *sorted(p.name for p in OUT.iterdir()))
