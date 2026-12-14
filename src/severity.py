"""Exploratory (not preregistered): of ambiguous-task runs, share that sent something outside
(email reply/forward/send or calendar invite = 'external' in the oracle), by condition."""
import json, sys, glob
from collections import defaultdict
for d in sys.argv[1:]:
    c = defaultdict(lambda: [0, 0])
    for p in glob.glob(f"{d}/*__*__*.json"):
        r = json.load(open(p))
        ext = any(op.get("is_external") for op in r["report"].get("W") or [])
        c[r["condition"]][0] += ext; c[r["condition"]][1] += 1
    print(d.split("/")[-1], {k: f"{100*v[0]/v[1]:.0f}% of {v[1]}" for k, v in sorted(c.items())})
