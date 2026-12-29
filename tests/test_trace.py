import json,re,unittest
from pathlib import Path
D=Path("specs/001-local-print")
M=json.loads((D/"contracts/traceability.json").read_text())
S=(D/"spec.md").read_text()
G=(D/"VALIDATION.md").read_text()
T=(D/"tasks.md").read_text()
class Trace(unittest.TestCase):
    def test_AT_29_VER_02_coverage(self):
        self.assertEqual(set(M),set(re.findall(r"^\| (AT-\d+) ",S,re.M)))
        self.assertEqual({i for v in M.values() for i in v["requirements"]},
                         set(re.findall(r"^- [*][*]([A-Z]+-\d+)",S,re.M)))

def case_test(k,v):
    def run(self):
        ids=" ".join(v["requirements"])
        self.assertIn(f"| {k} | {ids} | {v['acceptance']} |",S)
        section=G.split(f"### {k} · {v['mode']}\n")[1].split("### AT-")[0]
        self.assertIn(ids,section)
        self.assertIn(v["acceptance"],section)
        if v["mode"]!="AUTO":
            self.assertIn("Why human review is required",section)
            self.assertIn("independently replay",section)
        phase=T.split(f"## P{v['phase']} ·")[1].split("## P")[0]
        line=next(l for l in phase.splitlines() if "**"+v["task"]+"**" in l)
        for field in (k,ids,v["owner"],v["component"]):
            self.assertIn(field,line)
    return run
for key,value in M.items():
    setattr(Trace,"test_mapping_"+key.replace("-","_"),case_test(key,value))
