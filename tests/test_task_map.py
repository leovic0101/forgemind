"""Development documentation checks only. No product acceptance."""
from pathlib import Path
import sys, unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import task_map as tm

SAMPLE="""## M0 · Demo
- [ ] **M0-01** · Compass · docs · depends on none · REF
  - Check assumptions.
  - [x] One check passed.
- [ ] **M0-02** · Atlas · docs · depends on M0-01 · REF
  - Inspect only.
## P0 · Preparation
- [ ] **T01** · Probe · tests · depends on M0-02 · REF
  - Run checks.
## P1 · Follow up
- [ ] **T02** · Probe · tests · depends on P0 exit · REF
  - Repeat checks.
"""
PLAN="| P0 | Preparation | Review evidence |"
class TaskMap(unittest.TestCase):
    def load(self,src=SAMPLE):
        return tm.parse(src,PLAN)['tasks']
    def test_scope(self):
        tasks=self.load()
        self.assertEqual(tasks['T02']['deps'],['P0'])
        self.assertEqual(tasks['P0']['deps'],['T01'])
        self.assertEqual(tasks['P0']['goal'],'Review evidence')
        self.assertEqual(tm.dependencies('T18–T21 and all simulation gates'),['T18','T19','T20','T21','SIM'])
    def test_progress(self):
        self.assertEqual(self.load()['M0-01']['status'],'Progress')
        t=self.load(SAMPLE.replace('- [ ] **M0','- [x] **M0'))
        self.assertEqual(t['M0-01']['status'],'Checked')
        self.assertEqual(t['M0-02']['status'],'Hold')
        self.assertEqual(t['T01']['status'],'Open')
    def test_invalid(self):
        for old,new in [('depends on none','depends on ZZZ'),('depends on none','depends on T02'),('**T02**','**T01**'),('depends on none','depends on T99')]:
            with self.subTest(new=new),self.assertRaises(ValueError):
                self.load(SAMPLE.replace(old,new,1))
    def test_escaping(self):
        payload='</script><img src=x onerror=alert(1)>'
        html=tm.render(SAMPLE+'  - '+payload,PLAN)
        self.assertNotIn(payload,html)
        self.assertIn('default-src',html)
    def test_current(self):
        spec=ROOT/'specs/001-local-print'
        src=(spec/'tasks.md').read_text()
        plan=(spec/'plan.md').read_text()
        self.assertEqual((ROOT/'docs/task-map.html').read_bytes(),tm.render(src,plan,tm.handoffs()).encode())
    def test_changes(self):
        src=SAMPLE+'  - **Blocked:** No evidence.\n  - **Next:** Confirm independently.\n'
        self.assertEqual(self.load(src)['T02']['next'],'Confirm independently.')
        self.assertEqual(self.load(src)['T02']['status'],'Blocked')
        self.assertEqual(self.load(src+'  - **Resumed:** Found evidence.')['T02']['status'],'Progress')
        self.assertNotEqual(tm.render(src,PLAN),tm.render(SAMPLE,PLAN))
