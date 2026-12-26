"""Read the narration cue by cue and derive the timeline from the generated audio."""
from pathlib import Path
import json, sys, wave
import numpy as np
base=Path(__file__).resolve().parent
root=base.parent
out=root/'rendered'
out.mkdir(exist_ok=True)
deck=json.loads((root/'data.json').read_text())['deck']
script=json.loads((base/'narration.json').read_text())
demo='--test' in sys.argv
if not demo:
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
np.random.seed(26)
timeline=[]
n=0
with wave.open('lecture.wav','wb') as track, (out/'MSRA26.en.srt').open('w') as enfile, (out/'MSRA26.ko.srt').open('w') as kofile:
 track.setparams((1,2,SR,0,'NONE','not compressed'))
 for slide,d in enumerate(deck,1):
  key=str(slide)
  if demo and key not in script:continue
  groups=script[key]
  assert len(groups)==max(1,len(d['rows'])-1)
  print('Slide',slide,d['key'],round(n/SR,1),flush=True)
  for j,group in enumerate(groups):
   for h,(ko,en) in enumerate(group):
    a=speak(ko)
    lead=0.24 if not j and not h else 0.12
    tail=0.32 if h<len(group)-1 else (0.97 if j==len(groups)-1 else .47)
    duration=len(a)/SR+lead+tail
    samples=round(max(duration,len(en)/17.8)*SR)
    start=n/SR
    track.writeframesraw(bytes(2*round(lead*SR)))
    track.writeframesraw((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
    track.writeframesraw(bytes(2*(samples-len(a)-round(lead*SR))))
    n+=samples
    end=n/SR
    timeline.append([slide,j,round(start,3),round(end,3),en,ko])
    enfile.write(srt_line(len(timeline),start,end,en))
    kofile.write(srt_line(len(timeline),start,end,ko))
(out/'timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,separators=(',',':')))
print(len(timeline),'captions,',n/SR,'seconds')
