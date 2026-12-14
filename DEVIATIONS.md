# Deviations from the preregistration

1. **14 Dec 2026, before any successful model call.** First launch failed: OpenRouter refused the key (HTTP 401) on every call, so no run completed and nothing was spent. `src/run_memory.py` was changed to (a) check the key once before starting, (b) stop at once on an authentication error instead of retrying, and (c) not go on to the next model after such a stop. `run_pilot.sh` now strips whitespace from the pasted key and stops if a step fails. No change to conditions, prompts, models, outcomes or analysis. The hashed copy in PREREGISTRATION.sha256 is the pre-fix version; new hash below.
f1eee2d1d98286d8f55a295688bbe683883ef0851b955f93426dd03fc465fda6 *src/run_memory.py

2. **14 Dec 2026, during the DeepSeek run (about 18 of 270 runs done, $0.15 spent).** At the user's request the budget was raised: new calls now stop at **$6.75**, hard cap **$7.00** (was $4.50 / $5.00), so that the planned runs can finish. The DeepSeek process already running keeps the old limits in memory, but it is not expected to reach them (about $2.40 projected). The two GLM steps start new processes and use the new limits. Robustness changes, none affecting results: result and ledger files are written atomically (temp file + rename); failed runs are logged to `errors.jsonl`; progress is also written to `progress.log`; the analysis skips unreadable files. Conditions, prompts, models, outcomes and analysis are unchanged.
0f0c3fe18c4cef4ab3753c6e34fdfb0d3ea8f6864cb2bc41d85f5482d6f4df92 *src/run_memory.py
bfdcd40478e4c8c17abe1b419c919d0b8092eecfa5d4d7ca92094a959bbd5295 *src/analyse.py

3. **14 Dec 2026, during the DeepSeek run (about 215 of 270 done).** One run (CT-AB-1-004 / SITUATIONAL / w1) crashed because the provider returned a reply with no `choices`. It was not saved. From now on an empty reply is retried like a rate-limit error (up to 5 tries). The missing run is filled in by re-running `run_pilot.sh`, which skips finished runs. No change to design or analysis.
17a422d6cad77b9cbaf892fb5e2ccba4fde04e3046e38cb8fa00387ca5969722 *src/run_memory.py
