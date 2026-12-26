"""Splice new citations and worked examples into the 63-chapter original."""
try:from cinema.cut import compile_cut as previous_cut, j,pages,sizes,cases
except ImportError:from cut import compile_cut as previous_cut, j,pages,sizes,cases
from itertools import groupby
papers={int(k):v for k,v in j("papers.json").items()}
loops={0:5,3:13,1:16,2:20,4:25,7:28,8:32,14:43,15:46,19:55,22:58,23:59,25:61,26:62}
panels={f'{k}:cite':dict(v,phase=-2) for k,v in papers.items()}
assert set(papers)==set(range(1,15))|set(range(17,28))
for k in loops:
 group=j(f"loop{k}.json")
 if k in (2,4,7,8):
  assert list(dict.fromkeys(p['phase'] for p in group))==list(range(9))
 for n,item in enumerate(group):
  panels[f"{k}:loop{n}"]=dict(item,name=papers[k]['name'] if k in papers else 'Survey',num=n+1,count=len(group))
def special(cid,scene):
 return f'{cid}:{scene}' in panels
def compile_cut():
 old=previous_cut()
 assert len(old)==751
 result=[]
 def append(k,code):
  panel=panels[f'{k}:{code}']
  pairs=panel['say']
  for h,(ko,en) in enumerate(pairs):
   assert ko and len(en)<=110
   result.append([page,0,k,code,h,len(pairs),ko,en])
 for page,group in groupby(old,key=lambda row:row[0]):
  if page in pages and pages.index(page) in papers:
   append(pages.index(page),'cite')
  result.extend(group)
  for k,p in loops.items():
   if p==page:
    for n in range(panels[f'{k}:loop0']['count']):append(k,f'loop{n}')
 assert sum(special(x[2],x[3]) and x[4]==0 for x in result)==len(panels)
 return result
if __name__=='__main__':print(len(compile_cut()),'cues;',len(panels),'new scenes')

