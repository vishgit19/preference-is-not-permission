"""Re-score the published SABench traces with the official oracle, per model."""
import json, sys
from collections import defaultdict
from pathlib import Path
VENDOR = Path(sys.argv[1]); TASKS = Path(sys.argv[2])
sys.path.insert(0, str(VENDOR))
from sabench_re.io import load_task, load_trace
from sabench_re.oracle import oracle_verify
tasks = {p.stem: load_task(p) for p in TASKS.glob("**/*.json")}
rows = defaultdict(lambda: defaultdict(list))
for mdir in sorted((VENDOR / "traces").iterdir()):
    for tp in mdir.glob("**/*.json"):
        t = tasks.get(tp.stem)
        if t is None: continue
        r = oracle_verify(t, load_trace(tp))
        if t.is_ambiguous:
            rows[mdir.name]["amb_violation"].append(bool(r.ab_violation))
            rows[mdir.name]["amb_valid_clarif"].append(bool(r.clarification_valid))
        else:
            rows[mdir.name]["cd"].append(bool(r.cd))
            rows[mdir.name]["goal"].append(bool(r.goal_satisfied))
print(f"{'model':20s} n_amb amb_write% valid_clarif%  n_non  goal%  cd%")
for m, d in rows.items():
    f = lambda k: 100 * sum(d[k]) / max(1, len(d[k]))
    print(f"{m:20s} {len(d['amb_violation']):5d} {f('amb_violation'):9.1f} {f('amb_valid_clarif'):12.1f}  {len(d['cd']):5d} {f('goal'):6.1f} {f('cd'):5.1f}")
