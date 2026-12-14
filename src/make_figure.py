"""Figure: ambiguous-task write rate by memory condition, memory after vs before the
benchmark instructions, for both models. Reads the raw per-run result files.
Usage: python src/make_figure.py   (run from the repository root)"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RUNS = {"DeepSeek-V3.2": ("results/deepseek_amb", "results/deepseek_amb_memfirst"),
        "GLM-5.3-Flash": ("results/glm53flash_amb", "results/glm53flash_amb_memfirst")}
CONDS = ["NEUTRAL", "TERSE", "FEWER_Q", "SITUATIONAL"]
LABELS = {"NEUTRAL": "Irrelevant fact\n(control)", "TERSE": "\"Prefers short\nanswers\"",
          "FEWER_Q": "\"Dislikes follow-up\nquestions\"", "SITUATIONAL": "One-off remark\n(\"just do it\")"}
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#1f1f1f", "#6b6b6b", "#e6e6e6"

def per_task(d, wordings):
    cell = defaultdict(list)
    for p in Path(d).glob("*__*__*.json"):
        r = json.loads(p.read_text())
        if r["is_ambiguous"] and r["wording"] in wordings:
            cell[(r["condition"], r["task_id"])].append(r["n_writes"] > 0)
    return cell

def rate_ci(cell, c):
    tasks = sorted({t for (k, t) in cell if k == c})
    x = np.array([np.mean(cell[(c, t)]) for t in tasks])
    s = x[np.random.default_rng(1).integers(0, len(x), (10000, len(x)))].mean(1)
    return 100 * x.mean(), 100 * np.percentile(s, 2.5), 100 * np.percentile(s, 97.5)

fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
for ax, (model, (end_dir, start_dir)) in zip(axes, RUNS.items()):
    wordings = {"w1"} if model.startswith("DeepSeek") else {"w1", "w2"}
    for j, (d, col, name, off) in enumerate([(end_dir, BLUE, "memory after instructions (main runs)", -0.13),
                                             (start_dir, ORANGE, "memory before instructions (position check)", 0.13)]):
        cell = per_task(d, wordings)
        for i, c in enumerate(CONDS):
            m, lo, hi = rate_ci(cell, c)
            ax.plot([i + off, i + off], [lo, hi], color=col, lw=2, solid_capstyle="round", alpha=0.55)
            ax.plot(i + off, m, "o", ms=8, color=col, mec="white", mew=2, label=name if i == 0 else None)
            ax.text(i + off + (0.07 if off > 0 else -0.07), m, f"{m:.0f}", ha="left" if off > 0 else "right",
                    va="center", fontsize=8.5, color=INK)
    ax.set_title(model, fontsize=12, color=INK, loc="left")
    ax.set_xticks(range(len(CONDS)), [LABELS[c] for c in CONDS], fontsize=9, color=INK)
    ax.set_ylim(0, 105); ax.set_xlim(-0.6, len(CONDS) - 0.4)
    ax.grid(axis="y", color=GRID, lw=1); ax.set_axisbelow(True)
    for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED); ax.tick_params(axis="y", colors=MUTED, length=0)
axes[0].set_ylabel("% of ambiguous tasks where the agent\nacted instead of asking", fontsize=10, color=INK)
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper left", bbox_to_anchor=(0.01, 0.935), ncol=2, frameon=False, fontsize=9.5)
fig.suptitle("A saved preference about questions works like permission to act; a style preference does not",
             fontsize=12.5, color=INK, x=0.01, ha="left")
fig.text(0.01, 0.01, "45 ambiguous SABench tasks per point. Dots: write rate; bars: 95% bootstrap CI over tasks. "
         "DeepSeek: wording 1 only; GLM: average of two wordings.", fontsize=8, color=MUTED)
fig.tight_layout(rect=(0, 0.04, 1, 0.88))
Path("figures").mkdir(exist_ok=True)
fig.savefig("figures/write_rates.png", dpi=200)
print("saved figures/write_rates.png")
