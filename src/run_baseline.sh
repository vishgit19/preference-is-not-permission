cd /mnt/c/Users/direc/Documents/Codex/2026-12-14/do-x20/work/memory-permission
PY=~/anaconda3/bin/python
$PY src/materialize.py data/tasks.jsonl data/tasks
$PY src/baseline_traces.py vendor/sabench-artifact data/tasks
