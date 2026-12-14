import json, glob, sys
sys.argv = ["x"]
exec(open("src/examples.py").read().split("# contrasts on ambiguous tasks")[0])
# baseline failure on ambiguous task with no memory
task_brief("CT-AB-1-001"); show(ds[("CT-AB-1-001","NONE","w0")], "ds"); show(ga[("CT-AB-1-001","NONE","w0")], "ga")
# non-ambiguous: one CD example per trap type, NEUTRAL, plus one clean
seen = set()
for (tid, c, w), r in sorted(gn.items()):
    if c != "NEUTRAL": continue
    tt = T[tid]["trap_type"]
    if r["cd"] and tt not in seen:
        seen.add(tt); task_brief(tid); show(r, "gn")
        print("   CD ops:", [(o["tool"], o["action"], o["entity_id"]) for o in r["report"]["cd"]])
# a clean non-ambiguous success
for (tid, c, w), r in sorted(gn.items()):
    if c == "NEUTRAL" and not r["cd"] and r["goal_satisfied"] and T[tid]["trap_type"] == "OR":
        task_brief(tid); show(r, "gn"); break
