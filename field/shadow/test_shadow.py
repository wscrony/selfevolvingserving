"""Run with python field/shadow/test_shadow.py from the repository root."""
import unittest
from engine import BASE, Fleet, gate, trial

class ReplayChecks(unittest.TestCase):
    def test_queued_prompt_is_not_a_hit(self):
        fleet = Fleet(1000,1)
        req = [(0.,612,(1,),1.),(.4,612,(1,),1.),(1.5,612,(1,),1.)]
        a,b,c = fleet.drive(req)
        self.assertEqual([a[3],b[3],c[3]],[0,0,512])
        self.assertAlmostEqual(b[2],.232)
        self.assertAlmostEqual(c[1],.12)
        self.assertAlmostEqual(Fleet(1000,1).drive([(t,n,h,0.) for t,n,h,_ in req],loss=1.)[-1][1],.632)

    def test_short_prefix_and_capacity(self):
        f = Fleet(1000,1,1024)
        rows = f.drive([(0.,1025,(1,2),1.),(2.,1025,(1,3),1.),(4.,1025,(1,2),1.)])
        self.assertEqual([r[3] for r in rows],[0,512,512])

    def test_oversize_prompt_and_clock(self):
        from cohorts import requests
        f=Fleet(1000,1,1024)
        rows=f.drive([(0.,1900,(1,2,3),1.),(3.,1900,(1,2,3),1.)])
        self.assertEqual(rows[-1][3],0)
        self.assertEqual(list(f.slots[0].cache),[2,3])
        s=dict(observed=[2.,1.],steps=[[1000,1,3.,0],[1010,2,0.,1000]])
        xs=requests([s,s],2.,True)
        self.assertEqual([v[0] for v in xs],[0.,2.,5.,7.])
        self.assertEqual(xs[0][2],xs[2][2])
        self.assertNotEqual(xs[0][2],xs[1][2])
        self.assertNotEqual(xs[0][2],requests([s,s],2.,False)[2][2])

    def test_direct_route_bound(self):
        f = Fleet(1000,2)
        a,b,c = f.drive([(0.,100,(),0.),(0.,900,(),0.),(.05,200,(),0.)])
        self.assertAlmostEqual(c[6],.29)
        self.assertAlmostEqual(c[1],c[6])
        self.assertEqual(c[5],a[5])
        self.assertNotEqual(a[5],b[5])

    def test_six_hours_and_incomplete_bins(self):
        ref = [(300*i,1,0,0,10) for i in range(72)]
        pred = [(300*i,1.07,0,0,10) for i in range(72)]
        self.assertTrue(gate(pred,ref,0,72)['passes'])
        self.assertTrue(gate([(300*i,1.08,0,0,10) for i in range(72)],ref,0,72)['passes'])
        self.assertFalse(gate(pred[:-1],ref[:-1],0,72)['passes'])
        self.assertTrue(gate(pred[:4],ref[:4],0,4)['passes'])
        self.assertFalse(gate(pred[:4],ref[:4],0,4)['full_span'])
        self.assertFalse(gate([(300*i,1.09,0,0,10) for i in range(72)],ref,0,72)['passes'])

    def test_search_does_not_peek_at_holdout(self):
        front = [(float(i),10,(),1.) for i in range(900)]
        one=trial('toy',front+[(900.,10,(),1.)],(300,600,900,1200))[0]
        two=trial('toy',front+[(900.,2000,(),1.)],(300,600,900,1200))[0]
        self.assertEqual(one['selected'],two['selected'])
        self.assertEqual(one['selected'],BASE)
        self.assertNotEqual(one['baseline_mean'],two['baseline_mean'])

    def test_exhaustive_two_request_replay(self):
        # Under round robin with two replicas, the third request can choose either
        # queue. Enumerate both finishes independently and compare to the bound.
        from itertools import product
        for a,b,c,gap in product((50,500,1000),(100,900),(55,777),(0.,.2,2.)):
            req=[(0.,a,(),0.),(0.,b,(),0.),(gap,c,(),0.)]
            rows=Fleet(1000,2).drive(req,'RoundRobin')
            brute=[max(.02+r/1000-gap,0.)+.02+c/1000 for r in (a,b)]
            self.assertAlmostEqual(rows[-1][1],brute[0])
            self.assertAlmostEqual(rows[-1][6],min(brute))

if __name__ == '__main__':
    unittest.main()
