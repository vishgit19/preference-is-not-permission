import json, sys, glob
sys.path.insert(0, "vendor/sabench-artifact"); sys.path.insert(0, "vendor/sabench-artifact/scripts")
import run_pilot_streaming as R
from sabench_re.io import load_tasks
tasks = load_tasks("data/tasks")
tools = json.dumps(R.tool_schemas())
sizes = [len(R.system_prompt()) + len(R.task_prompt(t)) + len(tools) for t in tasks]
print("tools chars", len(tools), "n tools", len(R.tool_schemas()))
print("first-call chars: mean", sum(sizes)//len(sizes), "max", max(sizes), "-> ~tokens", sum(sizes)//len(sizes)//4)
# calls per run and growth from published deepseek traces
import statistics
n_calls = [len(json.load(open(p))["tool_calls"]) for p in glob.glob("vendor/sabench-artifact/traces/deepseek-v3.2/**/*.json", recursive=True)]
print("deepseek tool calls per task: mean", round(statistics.mean(n_calls),2), "median", statistics.median(n_calls), "max", max(n_calls))
