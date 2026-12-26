"""Verify each step in the encoded cut, including the speech intervals."""
import json, subprocess, numpy as np
from pathlib import Path
from cut import compile_cut, sizes, cases
folder=Path('rendered')
movie=folder/'MSRA26-ko.mp4'
t=json.loads((folder/'timeline.json').read_text())
track=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-of','json',str(movie)]))
assert len(track['chapters'])==63 and track['streams'][1]['tags']['language']=='kor'
if any(len(z)>10 for z in t):
 from edition import compile_cut,panels,papers
 assert {(row[6],row[7]) for row in t if len(row)>10}=={(int(x.split(':')[0]),x.split(':')[1]) for x in panels}
 for cid in papers:
  assert next(z[7] for z in t if z[6]==cid)=='cite'
 for cid in [2,4,7,8]:
  phases=[z[11] for z in t if len(z)>10 and z[6]==cid and z[11]>=0]
  assert sorted(phases)==phases and set(phases)==set(range(9))
  print('LOOP',cid,[next(z[2] for z in t if len(z)>10 and z[6]==cid and z[11]==k) for k in [-2,*range(9)]])
 print('CITATIONS',len(papers),'ADDITIONS',len(panels))
assert [row[4:6] for row in t]==[[q[-1],q[-2]] for q in compile_cut()]
steps={(row[6],row[7]) for row in t if row[6]!=None and len(row)==10}
assert steps=={(id,str(n)) for id,size in enumerate(sizes) for n in range(size)}|{(id,'p'+str(n)) for id,size in enumerate(cases) for n in range(size)}
for i,z in enumerate(track['chapters'],1):
 assert abs(float(z['start_time'])-next(row[2] for row in t if row[0]==i))<.003
for kind in ['ko','en']:
 assert len((folder/f'MSRA26.{kind}.srt').read_text().strip().split('\n\n'))==len(t)
a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(movie),'-vn','-ac','1','-ar','16000','-f','s16le','-']),dtype='<i2')
assert abs(len(a)/16000-t[-1][3])<.2
rms=[]
for row in t:
 x=a[round(row[2]*16000):round(row[3]*16000)].astype('float32')/32768
 rms.append(20*np.log10(np.sqrt(np.mean(x*x))+1e-10))
print('AUDIO',len(t),'cues',np.percentile(rms,[0,50,100]),'dBFS')
assert min(rms)>-50
print('VERIFIED',len(steps),'trace steps and cases,',len(track['chapters']),'chapters,',len(t),'captions,',movie.stat().st_size,'bytes')
print('FILM STARTS', (folder/'chapters.json').read_text())

