import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from forgemind.guardian.policy import Simulation, Request

class Guardian(unittest.TestCase):
    def setUp(self):
        self.s = Simulation()
        self.r = Request("operator","start","fake","v1","fixture")
        self.assertTrue(self.s.grant("a",self.r,0))

    def test_AT_17_ACT_09(self):
        for action in ("heat","jog","raw","firmware","unknown"):
            self.assertFalse(self.s.grant(action,replace(self.r,action=action),0))

    def test_AT_18_ACT_03_binding(self):
        for field in vars(self.r):
            self.assertTrue(self.s.grant(field,self.r,0))
            self.assertFalse(self.s.simulate(field,replace(self.r,**{field:"cancel"}),1))
        self.assertFalse(self.s.simulate("a",self.r,60))
        self.assertFalse(self.s.events)

    def test_AT_18_ACT_03_concurrent(self):
        with ThreadPoolExecutor(4) as pool:
            results=list(pool.map(lambda _:self.s.simulate("a",self.r,59),range(12)))
        self.assertEqual(sum(results),1)
        self.assertEqual(self.s.events,[self.r])
        self.assertFalse(self.s.grant("a",self.r,60))

    def test_AT_25_SEC_05(self):
        self.s.freeze()
        self.assertFalse(self.s.simulate("a",self.r,1))
        self.assertFalse(self.s.grant("b",self.r,1))

    def test_AT_28_HITL_04(self):
        self.assertTrue(self.s.withdraw("a"))
        self.assertFalse(self.s.simulate("a",self.r,1))
        self.assertTrue(self.s.grant("b",self.r,1))
        self.assertTrue(self.s.simulate("b",self.r,2))
        self.assertFalse(self.s.withdraw("b"))
