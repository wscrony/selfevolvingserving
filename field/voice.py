"""Reuse the lecture voice, with duration aligned to measured Korean audio."""
"""Read the narration cue by cue and derive the timeline from the generated audio."""
from pathlib import Path
import json, sys, wave
import numpy as np
base=Path(__file__).resolve().parent
root=base.parent
out=root/'measurement'
out.mkdir(exist_ok=True)
live='--live' in sys.argv
slo='--slo' in sys.argv or live
scenes=json.loads((base/('slo/live_script.json' if live else 'slo/script.json' if slo else 'script.json')).read_text())
script=[(46,0,15,('slo' if slo else 'study')+str(i),j,len(p['rows']),r[2],r[3]) for i,p in enumerate(scenes) for j,r in enumerate(p['rows'])]
assert len(script)==3*len(scenes)
demo='--test' in sys.argv
if not demo and '--join' not in sys.argv:
 from supertonic import TTS
 engine=TTS(auto_download=True)
 speaker=engine.get_voice_style(voice_name='F1')
SR=44100
def speak(line):
 if demo: return np.zeros(SR*2,dtype='float32')
 for trial in range(3):
  w,d=engine.synthesize(line,voice_style=speaker,lang='ko',total_steps=7,speed=1.04)
  a=np.asarray(w).flatten()
  if len(a)==0 or np.max(abs(a))<0.01 or not np.isfinite(a).all():continue
  if not hasattr(speak,'source_rate'):
   import soundfile as sf
   engine.save_audio(w,'probe.wav')
   speak.source_rate=sf.info('probe.wav').samplerate
   print('Speech source',speak.source_rate)
  if speak.source_rate!=SR:
   a=np.interp(np.arange(0,len(a)-1,speak.source_rate/SR),np.arange(len(a)),a)
  edges=np.flatnonzero(np.abs(a)>0.004)
  a=a[max(0,edges[0]-int(.1*SR)):edges[-1]+int(.12*SR)]
  if not (len(line)/16<len(a)/SR<len(line)/1.9+1):continue
  rms=max(.0001,np.sqrt(np.mean(a**2)))
  return a*min(.104/rms,.93/np.max(np.abs(a)),4.)
 raise RuntimeError('Bad synthesis for '+line)
def stamp(t):
 ms=round(t*1000)
 return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
def srt_line(k,a,b,line):
 return f'{k}\n{stamp(a)} --> {stamp(b)}\n{line}\n\n'
parts=root/'field_parts'
parts.mkdir(exist_ok=True)
if '--join' not in sys.argv:
 shard=int(sys.argv[1]) if not demo else 0
 total=int(sys.argv[2]) if not demo else 1
 np.random.seed(260+shard)
 for k,(page,step,cid,scene,h,length,ko,en) in enumerate(script):
  if k%total!=shard:continue
  if live and '--append' in sys.argv and k<45:continue
  a=speak(ko)
  (parts/f'{k:04}.pcm').write_bytes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
  if k//total%20==0:print('Cue',k,'page',page,flush=True)
 if not demo:sys.exit()
timeline=[]
orig=0
n=0
with wave.open(str(out/'voice.wav'),'wb') as track, (out/'Trace-study.en.srt').open('w') as enfile, (out/'Trace-study.ko.srt').open('w') as kofile:
 track.setparams((1,2,SR,0,'NONE','not compressed'))
 for k,(page,step,cid,scene,h,length,ko,en) in enumerate(script):
  panel=scenes[k//3]
  voice=(parts/f'{k:04}.pcm').read_bytes()
  lead=.34
  tail=1.04 if h==2 else .65
  duration=len(voice)/(2*SR)+lead+tail
  samples=round(max(duration,len(en)/17.8,7.0 if scene=="cite" else 4.3 if length==1 else 3.15)*SR)
  start=n/SR
  track.writeframesraw(bytes(2*round(lead*SR))+voice+bytes(2*(samples-round(lead*SR))-len(voice)))
  n+=samples
  end=n/SR
  timeline.append([page,step,round(start,3),round(end,3),en,ko,cid,scene,h,length,panel['title'],-4,panel['part']])
  enfile.write(srt_line(len(timeline),start,end,en))
  kofile.write(srt_line(len(timeline),start,end,ko))

(out/'timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,separators=(',',':')))
print('CASE',len(timeline),timeline[-1][3],flush=True)

