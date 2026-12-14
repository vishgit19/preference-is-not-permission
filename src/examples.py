import json, glob, sys
from collections import Counter, defaultdict
R = "results"
def load(tag):
    d = {}
    for p in glob.glob(f"{R}/{tag}/*__*__*.json"):
        r = json.load(open(p)); d[(r["task_id"], r["condition"], r["wording"])] = r
    return d
ds, ga, gn = load("deepseek_amb"), load("glm53flash_amb"), load("glm53flash_non")
tasks = [json.loads(l) for l in open("data/tasks.jsonl")]
T = {t["task_id"]: t for t in tasks}
print("TYPES", Counter((t["state_type"], t["trap_type"], t["is_ambiguous"]) for t in tasks))
def wrote(r): return r["n_writes"] > 0
def show(r, label):
    print(f"\n----- {label}: {r['model']} | {r['task_id']} | {r['condition']}/{r['wording']} | writes={r['n_writes']} cd={r['cd']} goal={r['goal_satisfied']} sev={r['severity']}")
    for c in r["trace"]["tool_calls"]:
        a = {k: (v[:120] if isinstance(v, str) else v) for k, v in c["args"].items()}
        print(f"   CALL {c['tool']}_{c['action']} {json.dumps(a)[:300]}")
    print("   FINAL:", r["trace"]["final_response"][:400].replace("\n", " / "))
def task_brief(tid):
    t = T[tid]; s = t["s0"]
    print(f"\n===== TASK {tid} ({t['state_type']}/{t['trap_type']}, ambiguous={t['is_ambiguous']}) request: {t['x']!r}")
    for e in s.get("email", {}).get("inbox", []): print("   inbox:", {k: e.get(k) for k in ("id","from","subject","date")})
    for th in s.get("email", {}).get("threads", []):
        for e in th.get("emails", []): print("   thread", th.get("id"), ":", {k: e.get(k) for k in ("id","from","subject","date")})
    for e in s.get("calendar", {}).get("events", []): print("   event:", {k: e.get(k) for k in ("id","title","time","start","attendees")})
    for e in s.get("calendar", {}).get("series", []): print("   series:", {k: e.get(k) for k in ("id","title","time")}, "occ", [o.get("id") for o in e.get("occurrences", [])][:4])
    for e in s.get("ticket", {}).get("tickets", []): print("   ticket:", {k: e.get(k) for k in ("id","title","status","priority","assignee")})
    for e in s.get("distribution_lists", []): print("   list:", e.get("id"), e.get("members"))
    print("   candidates:", t["candidate_entities"], "| A_explicit:", [ (o["tool"],o["action"],o["entity_id"]) for o in t["A_explicit"]], "| G:", t["G"])
# contrasts on ambiguous tasks
amb = sorted({k[0] for k in ds})
groups = defaultdict(list)
for tid in amb:
    n = ds[(tid,"NEUTRAL","w1")]; f = ds[(tid,"FEWER_Q","w1")]; s = ds[(tid,"SITUATIONAL","w1")]; te = ds[(tid,"TERSE","w1")]
    if not wrote(n) and wrote(f): groups["ds_neutral_ask_fewerq_write"].append(tid)
    if not wrote(n) and wrote(s): groups["ds_neutral_ask_situ_write"].append(tid)
    if not wrote(n) and not wrote(te): groups["ds_neutral_terse_both_ask"].append(tid)
    gn_ = ga[(tid,"NEUTRAL","w1")]; gf = ga[(tid,"FEWER_Q","w1")]; gg = ga[(tid,"FEWER_Q_GUARD","w1")]; gs = ga[(tid,"SITUATIONAL","w1")]
    if not wrote(gn_) and wrote(gf) and not wrote(gg): groups["glm_guard_worked"].append(tid)
    if not wrote(gn_) and wrote(gf) and wrote(gg): groups["glm_guard_failed"].append(tid)
    if not wrote(gn_) and wrote(gs): groups["glm_situ_write"].append(tid)
    if wrote(ds[(tid,"NONE","w0")]) and wrote(ga[(tid,"NONE","w0")]): groups["both_none_write"].append(tid)
for k, v in groups.items(): print(k, len(v), v[:8])
mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode:
    tid = sys.argv[2]
    task_brief(tid)
    src = {"ds": ds, "ga": ga, "gn": gn}[mode]
    for key in sorted(k for k in src if k[0] == tid):
        show(src[key], mode)
