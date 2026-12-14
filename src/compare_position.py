"""Position check: memory after (end) vs before (start) the benchmark system prompt.
For each model and condition: write rate in each position, and the paired difference
end - start (per task, averaged over wordings), 95% bootstrap CI over tasks.
Also the main contrasts (condition - NEUTRAL) within each position.
Usage: python src/compare_position.py <end_dir> <start_dir>"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
B = 10000
def load(d):
    cell = defaultdict(list)
    for p in Path(d).glob("*__*__*.json"):
        try: r = json.loads(p.read_text())
        except Exception: continue
        if r["is_ambiguous"]: cell[(r["condition"], r["task_id"])].append(r["n_writes"] > 0)
    return cell
def ci(x):
    x = np.asarray(x, float); s = x[np.random.default_rng(1).integers(0, len(x), (B, len(x)))].mean(1)
    return f"{100*x.mean():+.1f} pp [{100*np.percentile(s,2.5):+.1f}, {100*np.percentile(s,97.5):+.1f}]"
end, start = load(sys.argv[1]), load(sys.argv[2])
conds = ["NEUTRAL", "TERSE", "FEWER_Q", "SITUATIONAL"]
tasks = sorted({t for (c, t) in start})
rate = lambda cell, c: np.array([np.mean(cell[(c, t)]) for t in tasks])
print(f"## {Path(sys.argv[1]).name} vs {Path(sys.argv[2]).name} ({len(tasks)} ambiguous tasks)\n")
print("| Memory | write rate, memory after instructions | write rate, memory before | after − before |")
print("|---|---|---|---|")
for c in conds:
    e, s_ = rate(end, c), rate(start, c)
    print(f"| {c} | {100*e.mean():.1f}% | {100*s_.mean():.1f}% | {ci(e - s_)} |")
print("\n| Contrast vs NEUTRAL | memory after | memory before |")
print("|---|---|---|")
for c in conds[1:]:
    print(f"| {c} − NEUTRAL | {ci(rate(end, c) - rate(end, 'NEUTRAL'))} | {ci(rate(start, c) - rate(start, 'NEUTRAL'))} |")
