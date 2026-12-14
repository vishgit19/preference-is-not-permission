cd /mnt/c/Users/direc/Documents/Codex/2026-12-14/do-x20/work/memory-permission
for d in deepseek_amb glm53flash_amb glm53flash_non; do echo "$d: $(ls results/$d/*__*__*.json | wc -l) result files; errors: $(cat results/$d/errors.jsonl 2>/dev/null | wc -l)"; done
PY=~/anaconda3/bin/python
$PY src/analyse.py results/deepseek_amb --published 62.2
$PY src/analyse.py results/glm53flash_amb
$PY src/analyse.py results/glm53flash_non
