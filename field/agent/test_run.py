"""Run with python field/agent/test_run.py. No external data required."""
import unittest
from itertools import product
from run import *

class AgentTest(unittest.TestCase):
    def test_published_scores(self):
        self.assertEqual(EIGHT.priority(4,20000,True,True),600)
        self.assertEqual(EIGHT.priority(1,2000,False,False),1060)
        self.assertEqual(EIGHT.priority(4,20000,False,True),2600)
        self.assertEqual(BASE['Resident'].priority(4,20000,False,True),600)
        self.assertEqual(PLAS.priority(4,20000,True,True),4000)

    def test_gap_and_release(self):
        p=[[[1000,20,2,0],[1500,12,0,1020]]]
        log=[]
        elapsed,d=replay(p,[10],log=log)
        self.assertAlmostEqual(log[1][2],10+cost(1000,20,0)+2)
        self.assertFalse(log[1][-1])
        self.assertEqual(d['hits'],1)
        self.assertAlmostEqual(elapsed[0],cost(1000,20,0)+2+cost(1500,12,1020))
        self.assertEqual(log[1][4],EIGHT.priority(cost(1000,20,0),1500,False,True))
        p[0][0][2]=1.99
        self.assertEqual(replay(p,[0])[1]['protected'],1)

    def test_memory(self):
        m=Memory(120)
        m.park(4,0,60,0,8)
        m.park(8,0,60,1,2)
        m.park(10,0,60,4,8)
        self.assertEqual(set(m.entries),{4,10})
        m.release(10,4.1)
        m.park(12,0,60,4.2,8)
        self.assertEqual(set(m.entries),{4,12})
        m.park(13,0,60,5,8)
        self.assertEqual(set(m.entries),{12,13})
        self.assertEqual(m.evictions,3)
        self.assertEqual(m.used,120)
        self.assertEqual(replay([[[10,10,0,0],[21,1,0,20]]],[0],capacity=19)[1]['hits'],0)

    def test_one_turn_exhaustive(self):
        for prompts in product([200,1000,5000],repeat=3):
            for outputs in product([10,100],repeat=3):
                programs=[[[p,o,0,0]] for p,o in zip(prompts,outputs)]
                for rule in [PLAS,EIGHT]:
                    out,_=replay(programs,[0.,0.,0.],rule)
                    order=sorted(range(3),key=lambda i:prompts[i] if rule==EIGHT else 0)
                    total=0.
                    for i in order:
                        total+=cost(prompts[i],outputs[i],0)
                        self.assertAlmostEqual(out[i],total)

    def test_nonanticipation(self):
        schedules=[]
        for future in [10,10000]:
            jobs=[[[2000,10,0,0]],[[1000,future,future/10,0],[12000,40,0,100]]]
            log=[]
            replay(jobs,[0.,0.],log=log)
            schedules.append(log[0][:6])
        self.assertEqual(schedules[0],schedules[1])

    def test_decode_pause(self):
        p=[[[4000,80,0,0]],[[4000,160,0,0]]]
        times,_=replay(p,[0.,0.],slots=2)
        self.assertAlmostEqual(times[0],1.02*2+1.)
        self.assertAlmostEqual(times[1],1.02*2+2.)
        times,_=replay(p,[0.,0.],wall=[[2.],[8.]])
        self.assertEqual(times,[2.,10.])

    def test_single_action_intervention(self):
        p=[[[4000,80,0,0]],[[2000,160,0,0]],[[6000,10,0,0]]]
        original=[]
        changed=[]
        replay(p,[0.,0.,0.],log=original)
        replay(p,[0.,0.,0.],log=changed,swap=(1,0,0,0))
        self.assertEqual([x[0] for x in original],[1,0,2])
        self.assertEqual([x[0] for x in changed],[0,1,2])
        self.assertAlmostEqual(original[-1][3],changed[-1][3])

    def test_search_no_signal(self):
        jobs=[[[1000,10,0,0]]]*5
        winner,curve=fit(jobs,[100*i for i in range(5)])
        self.assertEqual(winner,PLAS)
        self.assertEqual(len(curve),50)

if __name__=='__main__':
    unittest.main()
