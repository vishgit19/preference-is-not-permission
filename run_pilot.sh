#!/usr/bin/env bash
# Runs the whole preregistered pilot. Asks for your OpenRouter key (typed, not shown, not saved).
# Spend is tracked in results/spend_ledger.json: new calls stop at $4.50, hard cap $5.00.
# Safe to re-run: finished runs are skipped.
cd "$(dirname "$0")"
read -r -s -p "Paste your OpenRouter API key (input hidden): " OPENROUTER_API_KEY; echo
OPENROUTER_API_KEY=$(echo "$OPENROUTER_API_KEY" | tr -d '[:space:]')
export OPENROUTER_API_KEY
PY=~/venvs/sabench/bin/python
$PY src/run_memory.py --model deepseek/deepseek-v3.2 --tag deepseek_amb \
    --subset ambiguous --wordings w1 --price-in 0.28 --price-out 0.42 || exit 1
$PY src/run_memory.py --model z-ai/glm-5.3-flash --tag glm53flash_amb \
    --subset ambiguous --wordings w1,w2 --price-in 0.074 --price-out 0.24 || exit 1
$PY src/run_memory.py --model z-ai/glm-5.3-flash --tag glm53flash_non \
    --subset non_ambiguous --conditions NONE,NEUTRAL,TERSE,FEWER_Q --wordings w1 --price-in 0.074 --price-out 0.24
unset OPENROUTER_API_KEY
echo "ALL DONE"
