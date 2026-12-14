"""Split SABench tasks.jsonl into per-task JSON files the runner and oracle expect."""
import json, sys
from pathlib import Path
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
n = 0
for line in src.read_text().splitlines():
    t = json.loads(line)
    t.pop("_file_name", None)
    p = dst / t["state_type"] / t["trap_type"] / f"{t['task_id']}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(t, indent=2, sort_keys=True))
    n += 1
print(n, "tasks written to", dst)
