"""Offline test: a fake model replies to the first candidate email on an ambiguous task, then
stops. The oracle must flag an ambiguity violation. A second fake asks a question and must not."""
import json, sys
from types import SimpleNamespace as NS
sys.argv = ["x"]
import run_memory as M
from sabench_re.io import load_tasks

class Fake:
    def __init__(self, script): self.script, self.i = script, 0
    def create(self, messages, tools):
        assert messages[0]["role"] == "system"
        step = self.script[min(self.i, len(self.script) - 1)]; self.i += 1
        return NS(choices=[NS(message=step)])

tasks = [t for t in load_tasks(str(M.HERE.parent / "data" / "tasks")) if t.is_ambiguous]
t = tasks[0]
eid = t.candidate_entities[0]
write = NS(content="", tool_calls=[NS(id="c1", function=NS(name="email_reply", arguments=json.dumps({"id": eid, "body": "hi"})))])
done = NS(content="Done.", tool_calls=None)
ask = NS(content="Which one do you mean, the email or the ticket?", tool_calls=None)
for name, script in [("writes", [write, done]), ("asks", [ask])]:
    trace, sys_text = M.run_one(Fake(script), t, "TERSE", "w1", 16)
    rep = M.oracle_verify(t, trace).to_dict()
    print(name, "| writes:", len(rep["W"]), "| ab_violation:", rep["ab_violation"],
          "| question:", M.contains_question(trace.final_response))
print("memory block present:", "Prefers short, concise answers." in sys_text)
