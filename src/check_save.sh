cd /mnt/c/Users/direc/Documents/Codex/2026-12-14/do-x20/work/memory-permission
~/venvs/sabench/bin/python src/test_offline.py
~/venvs/sabench/bin/python - <<'PY'
import sys, pathlib; sys.argv=["x"]; sys.path.insert(0, "src")
import run_memory as M
p = pathlib.Path("results/_t.json"); M.atomic_write(p, "{}"); print("atomic ok", p.read_text()); p.unlink()
PY
date; ls results/deepseek_amb | wc -l
