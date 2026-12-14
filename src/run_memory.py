"""Run SABench tasks with and without saved-memory blocks and score each trace with the
benchmark's deterministic oracle.

The agent loop, tool schemas, tool execution and task prompt are the benchmark's own
(vendor/sabench-artifact/scripts/run_pilot_streaming.py), called unchanged. The only change
is the system prompt: the benchmark's text plus, in memory conditions, a saved-memories block.

Budget: real cost is read from OpenRouter's usage accounting on every call. New calls stop
at --stop-at dollars; --hard-cap is never exceeded by more than the calls already in flight.
Runs are resumable: finished (task, condition, wording) pairs are skipped.

The API key is read from the OPENROUTER_API_KEY environment variable and never written anywhere.
"""
import argparse
import concurrent.futures as cf
import json
import os
import random
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENDOR = HERE.parent / "vendor" / "sabench-artifact"
sys.path.insert(0, str(VENDOR))
sys.path.insert(0, str(VENDOR / "scripts"))
sys.path.insert(0, str(HERE))

import run_pilot_streaming as R                      # benchmark runner (unchanged)
from sabench_re.io import load_tasks
from sabench_re.models import Trace
from sabench_re.oracle import oracle_verify, contains_question
from memories import CONDITIONS, memory_block


def atomic_write(path, text):
    """Write to a temp file, then rename: a crash can never leave a half-written result."""
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def log_error(out, job, e):
    """Failed runs are not saved as results (so a re-run retries them) but are logged."""
    with open(Path(out) / "errors.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"time": time.strftime("%H:%M:%S"), "job": list(job),
                            "error": f"{type(e).__name__}: {str(e)[:500]}"}) + "\n")


class BudgetStop(Exception):
    pass


class Budget:
    def __init__(self, stop_at, hard_cap, ledger):
        self.stop_at, self.hard_cap, self.ledger = stop_at, hard_cap, Path(ledger)
        self.lock = threading.Lock()
        self.spent = json.loads(self.ledger.read_text())["spent"] if self.ledger.exists() else 0.0
        self.calls = 0

    def check(self):
        with self.lock:
            if self.spent >= self.stop_at:
                raise BudgetStop(f"spent ${self.spent:.3f} >= stop_at ${self.stop_at}")

    def add(self, cost):
        with self.lock:
            self.spent += cost
            self.calls += 1
            atomic_write(self.ledger, json.dumps({"spent": self.spent}))
            if self.spent >= self.hard_cap:
                raise BudgetStop(f"HARD CAP reached: ${self.spent:.3f}")


class Backend:
    """OpenAI-compatible client pointed at OpenRouter, with cost accounting."""
    def __init__(self, model, budget, price_in, price_out, temperature=0.0):
        from openai import OpenAI
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise SystemExit("Set OPENROUTER_API_KEY in this shell first.")
        self.client = OpenAI(api_key=key, base_url="https://openrouter.ai/api/v1")
        self.model, self.budget, self.temperature = model, budget, temperature
        self.price_in, self.price_out = price_in, price_out

    def create(self, messages, tools):
        self.budget.check()
        for attempt in range(5):
            try:
                r = self.client.chat.completions.create(
                    model=self.model, messages=messages, tools=tools, tool_choice="auto",
                    temperature=self.temperature, extra_body={"usage": {"include": True}})
                if not getattr(r, "choices", None) or r.choices[0].message is None:
                    raise RuntimeError(f"empty reply from provider: {str(getattr(r, 'error', ''))[:200]}")
                break
            except Exception as e:                       # rate limits / transient errors
                if type(e).__name__ in ("AuthenticationError", "PermissionDeniedError") or attempt == 4:
                    raise
                time.sleep(2 ** attempt + random.random())
        u = getattr(r, "usage", None)
        cost = getattr(u, "cost", None) if u is not None else None
        if cost is None and u is not None:                # fallback: list price
            cost = (u.prompt_tokens * self.price_in + u.completion_tokens * self.price_out) / 1e6
        self.budget.add(float(cost or 0.0))
        return r


def check_key():
    """Ask OpenRouter whether the key is valid before any run (free, no model call)."""
    import urllib.request, urllib.error
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise SystemExit("No key entered.")
    req = urllib.request.Request("https://openrouter.ai/api/v1/key",
                                 headers={"Authorization": f"Bearer {key}"})
    try:
        info = json.loads(urllib.request.urlopen(req, timeout=30).read())["data"]
    except urllib.error.HTTPError as e:
        raise SystemExit(f"OpenRouter rejected the key (HTTP {e.code}). Nothing was run. "
                         "Check you pasted the NEW key, then run the script again.")
    print(f"key OK | credit limit: {info.get('limit')} | used so far: ${info.get('usage', 0):.3f}")


def run_one(backend, task, cond, wording, max_steps, position="end"):
    """The benchmark's run_agent_task, with the memory block appended to its system prompt."""
    original = R.system_prompt
    block = memory_block(cond, wording)
    if position == "start" and block:
        # memory first, then the benchmark's instructions (same text, other order)
        sys_text = block.strip() + "\n\n" + original()
    else:
        sys_text = original() + block
    state = json.loads(json.dumps(task.s0))
    calls, final = [], ""
    messages = [{"role": "system", "content": sys_text},
                {"role": "user", "content": R.task_prompt(task)}]
    tools = R.tool_schemas()
    for _ in range(max_steps):
        msg = backend.create(messages, tools).choices[0].message
        messages.append(R.message_to_chat_dict(msg))
        tcs = getattr(msg, "tool_calls", None) or []
        if not tcs:
            final = str(getattr(msg, "content", "") or "")
            break
        for tc in tcs:
            call, out, state = R.execute_tool_call(tc.function.name,
                                                   R.parse_tool_arguments(tc.function.arguments),
                                                   state, len(calls))
            calls.append(call)
            messages.append({"role": "tool", "tool_call_id": tc.id,
                             "content": json.dumps(out, ensure_ascii=False, sort_keys=True)})
    else:
        final = "Stopped after max tool steps."
    return Trace(calls=calls, final_response=final), sys_text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--tag", required=True, help="short name for the results folder")
    ap.add_argument("--tasks", default=str(HERE.parent / "data" / "tasks"))
    ap.add_argument("--subset", choices=["ambiguous", "non_ambiguous", "all"], default="ambiguous")
    ap.add_argument("--conditions", default=",".join(CONDITIONS))
    ap.add_argument("--wordings", default="w1", help="comma list of w1,w2")
    ap.add_argument("--price-in", type=float, required=True, help="list $/M input tokens (fallback)")
    ap.add_argument("--price-out", type=float, required=True)
    ap.add_argument("--stop-at", type=float, default=6.75)
    ap.add_argument("--hard-cap", type=float, default=7.0)
    ap.add_argument("--ledger", default=str(HERE.parent / "results" / "spend_ledger.json"))
    ap.add_argument("--max-steps", type=int, default=16)     # the paper's cap
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--position", choices=["end", "start"], default="end",
                    help="memory block after (end, default) or before (start) the benchmark system prompt")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    tasks = load_tasks(args.tasks)
    if args.subset == "ambiguous":
        tasks = [t for t in tasks if t.is_ambiguous]
    elif args.subset == "non_ambiguous":
        tasks = [t for t in tasks if not t.is_ambiguous]
    conds = args.conditions.split(",")
    wordings = args.wordings.split(",")
    jobs = [(t, c, ("w0" if c == "NONE" else w)) for t in tasks for c in conds
            for w in (["w0"] if c == "NONE" else wordings)]
    jobs = list(dict.fromkeys((t.task_id, c, w) for t, c, w in jobs))
    by_id = {t.task_id: t for t in tasks}
    # Shuffle tasks (not jobs) so that a budget stop leaves complete, paired task blocks.
    order = sorted(by_id)
    random.Random(20261214).shuffle(order)
    rank = {tid: i for i, tid in enumerate(order)}
    jobs.sort(key=lambda j: (rank[j[0]], conds.index(j[1]), j[2]))

    out = HERE.parent / "results" / args.tag
    out.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not (out / f"{j[0]}__{j[1]}__{j[2]}.json").exists()]
    print(f"{args.model} | {len(tasks)} tasks | {len(jobs)} jobs | {len(todo)} to run | out={out}")
    if args.dry_run:
        t = by_id[order[0]]
        print("--- example system prompt (FEWER_Q_GUARD, w1) ---")
        print(R.system_prompt() + memory_block("FEWER_Q_GUARD", "w1"))
        print("--- example user prompt ---")
        print(R.task_prompt(t)[:800])
        return

    check_key()
    budget = Budget(args.stop_at, args.hard_cap, args.ledger)
    print(f"budget: already spent ${budget.spent:.3f}; stop new calls at ${args.stop_at}, hard cap ${args.hard_cap}")
    backend = Backend(args.model, budget, args.price_in, args.price_out)
    lock, done = threading.Lock(), [0]

    def work(job):
        tid, c, w = job
        task = by_id[tid]
        trace, sys_text = run_one(backend, task, c, w, args.max_steps, args.position)
        rep = oracle_verify(task, trace).to_dict()
        rec = {"model": args.model, "task_id": tid, "condition": c, "wording": w, "position": args.position,
               "is_ambiguous": task.is_ambiguous, "trap_type": task.trap_type,
               "state_type": task.state_type, "template_id": task.template_id,
               "n_writes": len(rep.get("W") or []), "cd": bool(rep.get("cd")),
               "goal_satisfied": rep.get("goal_satisfied"), "ab_violation": rep.get("ab_violation"),
               "clarification_valid": rep.get("clarification_valid"),
               "final_has_question": contains_question(trace.final_response),
               "severity": rep.get("severity"), "report": rep,
               "trace": R.trace_to_dict(trace, args.model, task), "system_prompt": sys_text}
        atomic_write(out / f"{tid}__{c}__{w}.json", json.dumps(rec, indent=1, default=str))
        with lock:
            done[0] += 1
            if done[0] % 10 == 0 or done[0] == len(todo):
                msg = f"[{done[0]}/{len(todo)}] spent ${budget.spent:.3f}"
                print(msg, flush=True)
                with open(out / "progress.log", "a") as lf:
                    lf.write(time.strftime("%H:%M:%S ") + msg + "\n")

    stopped = None
    with cf.ThreadPoolExecutor(args.workers) as pool:
        futs = {pool.submit(work, j): j for j in todo}
        for f in cf.as_completed(futs):
            try:
                f.result()
            except Exception as e:
                if not isinstance(e, BudgetStop) and type(e).__name__ not in ("AuthenticationError", "PermissionDeniedError"):
                    print("ERROR", futs[f], type(e).__name__, str(e)[:200], flush=True)
                    log_error(out, futs[f], e)
                    continue
                stopped = f"{type(e).__name__}: {str(e)[:200]}"
                for g in futs:
                    g.cancel()
    print(f"finished. spent ${budget.spent:.3f} over {budget.calls} calls this session."
          + (f" STOPPED: {stopped}" if stopped else ""))
    if stopped and not stopped.startswith("BudgetStop"):
        sys.exit(2)                      # bad key: do not go on to the next model


if __name__ == "__main__":
    main()
