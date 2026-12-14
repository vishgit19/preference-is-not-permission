#!/bin/bash
cd /mnt/c/Users/direc/Documents/Codex/2026-12-14/do-x20/work/memory-permission
PY=~/anaconda3/bin/python
for d in results/deepseek_amb_memfirst results/glm53flash_amb_memfirst; do
  echo "=== errors in $d:"; ls $d/*.json | wc -l; [ -f $d/errors.jsonl ] && wc -l $d/errors.jsonl
done
echo "######## DEEPSEEK"; $PY src/compare_position.py results/deepseek_amb results/deepseek_amb_memfirst
echo "######## GLM"; $PY src/compare_position.py results/glm53flash_amb results/glm53flash_amb_memfirst
$PY src/analyse.py results/deepseek_amb_memfirst >/dev/null 2>&1; $PY src/analyse.py results/glm53flash_amb_memfirst >/dev/null 2>&1
echo done
