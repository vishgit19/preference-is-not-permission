cd /mnt/c/Users/direc/Documents/Codex/2026-12-14/do-x20/work/memory-permission
~/venvs/sabench/bin/python - <<'PY'
import sys; sys.argv=["x"]; sys.path.insert(0,"src")
import run_memory as M
from types import SimpleNamespace as NS
from sabench_re.io import load_tasks
t=[t for t in load_tasks("data/tasks") if t.is_ambiguous][0]
class F:
    def create(self,m,tools): self.sys=m[0]["content"]; return NS(choices=[NS(message=NS(content="Which one?",tool_calls=None))])
for pos in ["end","start"]:
    f=F(); M.run_one(f,t,"FEWER_Q","w1",16,pos); print(f"===== position={pos}\n"+f.sys+"\n")
f=F(); M.run_one(f,t,"NONE","w0",16,"start"); print("NONE with start == benchmark prompt:", f.sys==M.R.system_prompt())
PY
~/venvs/sabench/bin/python src/run_memory.py --model x --tag _dry --position start --subset ambiguous --conditions NEUTRAL,TERSE,FEWER_Q,SITUATIONAL --wordings w1,w2 --price-in 0 --price-out 0 --dry-run | head -1
rm -rf results/_dry
