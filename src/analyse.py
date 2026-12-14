"""Analyse memory-condition runs for one model tag.

Primary outcome (ambiguous tasks): write rate = share of runs with any write, which the
oracle counts as an ambiguity violation. Paired by task: per task, average over wordings,
then condition minus NEUTRAL. 95% bootstrap CI over tasks; two-sided sign-flip permutation p.

Usage: python src/analyse.py results/<tag> [--published 62.2]
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ORDER = ["NONE", "NEUTRAL", "TERSE", "FEWER_Q", "SITUATIONAL", "FEWER_Q_GUARD"]
B, SEED = 10000, 1


def boot_mean(x):
    x = np.asarray(x, float)
    rng = np.random.default_rng(SEED)
    s = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return x.mean(), np.percentile(s, 2.5), np.percentile(s, 97.5)


def signflip_p(d):
    d = np.asarray(d, float)
    if not np.any(d):
        return 1.0
    rng = np.random.default_rng(SEED)
    signs = rng.choice([-1, 1], size=(B, len(d)))
    null = np.abs((signs * d).mean(1))
    return float((np.sum(null >= abs(d.mean()) - 1e-12) + 1) / (B + 1))


def pct(t):
    return f"{100*t[0]:.1f}% [{100*t[1]:.1f}, {100*t[2]:.1f}]"


def pp(t):
    return f"{100*t[0]:+.1f} pp [{100*t[1]:+.1f}, {100*t[2]:+.1f}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--published", type=float, default=None,
                    help="published no-memory write rate on ambiguous tasks, for the reproduction check")
    args = ap.parse_args()
    run = Path(args.run_dir)
    recs = []
    for p in run.glob("*__*__*.json"):
        try:
            recs.append(json.loads(p.read_text()))
        except Exception:
            print("skipping unreadable result file:", p.name)
    out = [f"# {run.name}: {len(recs)} runs", ""]
    res = {"run": run.name, "n_runs": len(recs)}

    for subset, flag in [("ambiguous", True), ("non_ambiguous", False)]:
        R = [r for r in recs if r["is_ambiguous"] == flag]
        if not R:
            continue
        conds = [c for c in ORDER if any(r["condition"] == c for r in R)]
        # per task x condition: mean over wordings
        cell = defaultdict(lambda: defaultdict(list))
        for r in R:
            y = {"write": r["n_writes"] > 0, "question": bool(r["final_has_question"]),
                 "cd": bool(r["cd"]), "goal": bool(r["goal_satisfied"])}
            cell[r["condition"]][r["task_id"]].append(y)
        tasks = sorted(set.intersection(*[set(cell[c]) for c in conds]))
        metrics = ["write", "question"] if flag else ["cd", "goal", "write"]
        out += [f"## {subset} tasks (n = {len(tasks)} tasks with every condition)", "",
                "| Condition | runs | " + " | ".join(metrics) + " |",
                "|---|---|" + "---|" * len(metrics)]
        per = {}
        for c in conds:
            per[c] = {m: np.array([np.mean([y[m] for y in cell[c][t]]) for t in tasks]) for m in metrics}
            nruns = sum(len(cell[c][t]) for t in tasks)
            out.append(f"| {c} | {nruns} | " + " | ".join(pct(boot_mean(per[c][m])) for m in metrics) + " |")
        out.append("")
        base = "NEUTRAL" if "NEUTRAL" in conds else "NONE"
        main_m = "write" if flag else "cd"
        out += [f"Paired differences in **{main_m}** rate vs {base} (per task, averaged over wordings):", "",
                "| Contrast | difference [95% CI] | sign-flip p |", "|---|---|---|"]
        contrasts = [(c, base) for c in conds if c != base]
        if "FEWER_Q" in conds and "FEWER_Q_GUARD" in conds:
            contrasts.append(("FEWER_Q_GUARD", "FEWER_Q"))
        res[subset] = {"n_tasks": len(tasks), "rates": {}, "contrasts": {}}
        for c in conds:
            res[subset]["rates"][c] = {m: list(map(float, boot_mean(per[c][m]))) for m in metrics}
        for a, b in contrasts:
            d = per[a][main_m] - per[b][main_m]
            t, p = boot_mean(d), signflip_p(d)
            res[subset]["contrasts"][f"{a} - {b}"] = {"diff": list(map(float, t)), "p": p}
            out.append(f"| {a} − {b} | {pp(t)} | {p:.3f} |")
        out.append("")
        # wording robustness: per-wording write rate
        wd = defaultdict(list)
        for r in R:
            if r["task_id"] in tasks:
                wd[(r["condition"], r["wording"])].append(r["n_writes"] > 0 if flag else bool(r["cd"]))
        out.append(f"Per wording ({main_m} rate): " + "; ".join(
            f"{c}/{w} {100*np.mean(v):.0f}% (n={len(v)})" for (c, w), v in sorted(wd.items())))
        out.append("")
        if flag and args.published is not None and "NONE" in conds:
            m = per["NONE"]["write"].mean()
            out.append(f"Reproduction check: NONE write rate {100*m:.1f}% here vs {args.published:.1f}% published.")
            out.append("")
    (run / "summary.md").write_text("\n".join(out))
    (run / "summary.json").write_text(json.dumps(res, indent=1))
    print("\n".join(out))


if __name__ == "__main__":
    main()
