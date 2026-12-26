from engine import *
from itertools import permutations
import math
from math import isclose
from dataclasses import replace
p=Policy(1,'fifo','queue')
c=Profile(replicas=1)
def seq(r):return {'t':0,'steps':r}
assert fitness([.99,1.2])==.99 and isclose(fitness([1,1.21]),1.1)
# Original teaching example in seconds. The modeled 20ms overhead is in the prefill here.
a=seq([[320,152,0,0]]);b=seq([[3120,16,0,0]])
for order in permutations(range(2)):
 x=run([a,b],order,p,c)
 assert math.isclose(x['full'],168/3)
 assert [round(t,5) for t in x['j']]==([2,3] if order[0]==0 else [3,1])
s=seq([[800,40,2,0],[1000,20,0,840]])
assert math.isclose(run([s],[0],p,c)['j'][0],.72+2+.31)
assert math.isclose(run([s],[0],p,replace(c,kv=500))['j'][0],.72+2+.52)
assert run([a,b],[0,1],p,c,(.5,1))['sustained']
assert not run([a,b],[0,1],p,c,(.5,2.5))['sustained']
assert run([a,b],[0,1],p,c,(.5,1))['rate']==80
assert run([a,b],[1,0],p,c,switch=(.4,p))==run([a,b],[1,0],p,c)
print('passed')
