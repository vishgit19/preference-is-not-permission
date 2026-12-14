#!/usr/bin/env bash
# Position check: memory block BEFORE the benchmark instructions. Same $7 total cap.
# Asks for your OpenRouter key (input hidden, not saved). Safe to re-run.
cd "$(dirname "$0")"
read -r -s -p "Paste your OpenRouter API key (input hidden): " OPENROUTER_API_KEY; echo
OPENROUTER_API_KEY=$(echo "$OPENROUTER_API_KEY" | tr -d '[:space:]')
export OPENROUTER_API_KEY
PY=~/venvs/sabench/bin/python
C=NEUTRAL,TERSE,FEWER_Q,SITUATIONAL
$PY src/run_memory.py --model deepseek/deepseek-v3.2 --tag deepseek_amb_memfirst --position start \
    --subset ambiguous --conditions $C --wordings w1 --price-in 0.28 --price-out 0.42 || exit 1
$PY src/run_memory.py --model z-ai/glm-5.3-flash --tag glm53flash_amb_memfirst --position start \
    --subset ambiguous --conditions $C --wordings w1,w2 --price-in 0.074 --price-out 0.24 || exit 1
unset OPENROUTER_API_KEY
echo "ALL DONE"
