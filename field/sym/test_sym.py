"""Offline invariants. Run from the repository root with python field/sym/test_sym.py."""
import unittest
import json
import hashlib
from pathlib import Path
from plan import replay, service
from paired import paired
from gate_bound import accept
from fractions import Fraction
from itertools import combinations
from run import cohort, select


class TestPlan(unittest.TestCase):
    def test_one_agent(self):
        xs = [{'steps':[[4000,80,5,0],[5000,160,0,4000]]}]
        f = lambda q0,q1: 0
        for mode in ['once','refresh','round']:
            row,j = replay(xs,[0.],f,mode)
            self.assertEqual(row['reuse'],4000)
            self.assertAlmostEqual(j[0],service(4000,80,0)+5+service(5000,160,4000))
            self.assertEqual(row['queue'],0.)
        row,nohit = replay(xs,[0.],f,'once',capacity=4079)
        self.assertEqual(row['reuse'],0)
        self.assertAlmostEqual(nohit[0]-j[0],1.)

    def test_equal_clock_fifo(self):
        xs = [{'steps':[[4000,80,0,0]]}]*3
        _,j = replay(xs,[0.,0.,0.],lambda a,b:0,policy='round')
        self.assertAlmostEqual(j[0],2.02)
        self.assertAlmostEqual(j[1],2.02)
        self.assertAlmostEqual(j[2],4.04)

    def test_migration(self):
        xs = [{'steps':[[4000,80,0,0],[5000,160,0,4000],[7000,80,0,5000]]}]
        decisions = iter([0,1,0])
        row,j = replay(xs,[0.],lambda a,b:next(decisions),policy='refresh')
        self.assertEqual(row['reuse'],0)
        self.assertEqual(row['migrations'],2)


class TestSavedResults(unittest.TestCase):
    def test_full_projection(self):
        home=Path(__file__).resolve().parent
        plan=json.loads((home/'plan.json').read_text())
        raw=home.parent/'traces.json'
        if raw.exists():
            self.assertEqual(hashlib.sha256(raw.read_bytes()).hexdigest(),plan['traces_sha256'])
        data=plan['results']
        self.assertEqual(sum(x['n'] for x in data.values()),10740)
        self.assertEqual(sum(x['calls'] for x in data.values()),154359)
        self.assertEqual(sum(len(x['schedules']) for x in data.values()),96)
        for x in data.values():
            for y in x['schedules'].values():
                self.assertEqual(y['once']['migrations'],0)
                for a in y.values():
                    self.assertLessEqual(a['faster_20']+a['slower_20'],x['n'])
                    self.assertGreaterEqual(a['mean']+.002,a['service']+a['queue'])

    def test_original_output(self):
        home=Path(__file__).resolve().parent
        data=json.loads((home/'summary.json').read_text())['results']
        self.assertEqual(data['swebench-multilingual']['idle']['violations'],105)
        for d in data.values():
            r=d['idle']
            self.assertLessEqual(r['violations'],r['moves'])
            self.assertLessEqual(r['moves'],r['splits'])
            a=r['first']
            self.assertEqual(a['test'][0]-a['test'][1],a['lost']-a['gained'])


class TestPaired(unittest.TestCase):
    def test_complete_pair(self):
        db = {i:{'a':(1,10,.2),'b':(0,1,.4)} for i in range(50)}
        for i in range(12):
            db[i]['c']=(1,20,.1)
        self.assertEqual(cohort(db)[0], ['a','b'])
    def test_acceptance_exhaustive(self):
        # Compare closed-form finite-population counts to literal subset enumeration.
        for k in [2,5,20]:
            values=[1]*4+[-1]*3+[0]*15
            literal=list(20*sum(v)<=k for v in combinations(values,k))
            self.assertEqual(accept(22,4,3,k), Fraction(sum(literal),len(literal)))

    def test_gate_boundary(self):
        # Test doubles for the adapter. run.py separately tests the official functions.
        method=(lambda y,x,_:(y['pass']>=x['pass']-1,),lambda *a:dict(moved=True),{-1:'ok'})
        same={'a':(1,10,.2),'b':(1,1,.4)}
        diff={'a':(1,10,.2),'b':(0,1,.4)}
        dev=[same]*19+[diff]
        row=select(dev,[same]*19+[diff],method)
        self.assertTrue(row['moved'])
        self.assertFalse(row['breach'])
        bad=select(dev,[diff]*20,method)
        self.assertTrue(bad['breach'])
        self.assertEqual(paired(bad,123)['new_minus_old_pp'],-100.)
        self.assertEqual((row['a'],row['b']),(bad['a'],bad['b']))
        self.assertFalse(select([same]*18+[diff]*2,[same]*20,method)['moved'])


if __name__=='__main__':
    unittest.main()
