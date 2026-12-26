"""Insert the new experiments between chapters 46 and 47 of the published lecture."""
from pathlib import Path
import json, subprocess as sp, os, sys, shutil
import numpy as np
base=Path(__file__).resolve().parent
os.chdir(base.parent)
live='--live' in sys.argv
slo='--slo' in sys.argv or live
version="v5" if slo else "v4"
dst=Path("release7" if live else "release6" if slo else "release5")
dst.mkdir(exist_ok=True)
case=Path("measurement")
old=json.loads((base.parent/f'cinema/{version}-timeline.json').read_text())
new=json.loads((case/'timeline.json').read_text())
assert len(old)==(1145 if slo else 1046) and len(new)==len(json.loads((base/('slo/live_script.json' if live else 'slo/script.json' if slo else 'script.json')).read_text()))*3
cut=next(k for k,r in enumerate(old) if r[0]==47)
start=old[cut][2]
duration=new[-1][3]
def shift(r,by):
 return r[:2]+[round(r[2]+by,3),round(r[3]+by,3)]+r[4:]
full=old[:cut]+[shift(r,start) for r in new]+[shift(r,duration) for r in old[cut:]]
def jsonout(name,v):(dst/name).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')))
def stamp(t):
 ms=round(t*1000)
 return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
def tracks():
 assert len(full)==len(old)+len(new) and all(abs(a[3]-b[2])<.002 for a,b in zip(full,full[1:]))
 assert sum(t[7]=='cite' for t in full)==25
 assert len({(r[6],r[7]) for r in full if r[6] is not None and len(r)==10})==253
 jsonout('timeline.json',full)
 jsonout('study-timeline.json',new)
 starts=[next(t[2] for t in full if t[0]==p) for p in range(1,64)]+[full[-1][3]]
 jsonout('chapters.json',starts)
 print('CASESTARTS',json.dumps([next(v[2] for v in full if len(v)==13 and v[12]==k) for k in ['field','field-symbio','field-agent','field-shadow','field-rsi','field-gpu','field-close']]))
 for name,idx in [('en',4),('ko',5)]:
  with (dst/f'MSRA26.{name}.srt').open('w') as f:
   for i,row in enumerate(full):
    f.write(f'{i+1}\n{stamp(row[2])} --> {stamp(row[3])}\n{row[idx]}\n\n')
  shutil.copy(case/f'Trace-study.{name}.srt',dst)
 deck=json.loads((base.parent/'data.json').read_text())['deck']
 with open('case.ffmeta','w') as f:
  f.write(';FFMETADATA1\ntitle=Self-Evolving Scheduling for Agentic AI\n')
  for i,(a,b) in enumerate(zip(starts,starts[1:])):
   title=deck[i]['title'] if i!=45 else 'Four policies compared on one example and recorded workloads'
   f.write('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%02d · %s\n'%(round(a*1000),round(b*1000),i+1,title))
 print('TOTAL',duration,full[-1][3],flush=True)
def mux():
 oldname=f'{version}-original.mp4'
 clip='Trace-study-ko.mp4'
 shutil.copy(case/clip,dst)
 oldtiming=json.loads(Path(f'{version}-original.json').read_text())
 assert oldtiming==old
 # Read *all* original video frames in one pass. An accurate input seek can
 # discard a boundary frame and advance the entire variable-frame-rate suffix.
 source_pts=[float(x.split(',')[0]) for x in sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',oldname]).decode().splitlines() if x.strip()]
 if slo:
  # If the previous muxer flagged an endpoint packet discard, restore the missing frame.
  decoded=int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',oldname]).decode().strip())
  print('DECODED',decoded,'packets',len(source_pts),flush=True)
  assert decoded in (len(source_pts),len(source_pts)-1)
 closest=min(source_pts,key=lambda x:abs(x-start))
 assert abs(closest-start)<.045
 print('SOURCE',len(source_pts),'cut',start,closest,'end',source_pts[-1],old[-1][3],flush=True)
 # Keep even the last frame of the previous chapter strictly before the insert.
 cut_index=source_pts.index(closest)
 assert source_pts[cut_index-1]<start
 filters=[]
 # The v4 edit list flags its ending PTS as discard. It times the hold of
 # the preceding frame. Restore that marker with an identical last image.
 if not slo:assert abs(source_pts[-1]-8058.523)<.0005 and len(source_pts)==13250
 last=round(source_pts[-1]*1_000_000)
 insert=round(start*1000000)
 suffix=round((start+duration-closest)*1000000)
 if slo and decoded==len(source_pts):
  # In v5 the frame hold was already restored. Never add a second endpoint.
  filters.append(f"[0:v]settb=AVTB,setpts='PTS+gte(N,{cut_index})*{suffix}'[oldv]")
 else:
  filters.append(f"[0:v]tpad=stop_mode=clone:stop=1,settb=AVTB,setpts='if(eq(N,{len(source_pts)-1}),{last},PTS)+gte(N,{cut_index})*{suffix}'[oldv]")
 filters.append(f'[1:v]settb=AVTB,setpts=PTS-STARTPTS+{insert}[newv]')
 filters.append('[oldv][newv]interleave=nb_inputs=2:duration=longest[vo]')
 for i,length in enumerate([start,duration,old[-1][3]-start]):
  filters.append(f'[{i}:a]aresample=44100,apad,atrim=end_sample={round(length*44100)},asetpts=N/SR/TB[a{i}]')
 filters.append('[a0][a1][a2]concat=n=3:v=0:a=1[ao]')
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',oldname,'-i',str(dst/clip),'-ss',str(start),'-i',oldname,'-i','case.ffmeta',
  '-filter_complex',';'.join(filters),'-map','[vo]','-map','[ao]','-map_chapters','3','-map_metadata','3','-fps_mode','vfr','-enc_time_base:v','1:1000',
  '-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','15','-bf','0','-g','12','-c:a','aac','-b:a','112k','-ar','44100','-metadata:s:a:0','language=kor','-movflags','+faststart',str(dst/'MSRA26-ko.mp4')],check=True)
def check(mp4,ts,lecture):
 st=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-of','json',str(mp4)]))
 video,audio=st['streams'][:2]
 print(mp4,mp4.stat().st_size,video['duration'],audio['duration'],len(ts),flush=True)
 assert (video['width'],video['height'],video['codec_name'])==(1600,900,'h264')
 assert audio['codec_name']=='aac' and audio['tags']['language']=='kor'
 assert abs(float(video['duration'])-ts[-1][3])<.30
 assert abs(float(audio['duration'])-ts[-1][3])<.30
 if lecture:
  assert len(st['chapters'])==63
  for k,c in enumerate(st['chapters'],1):
   assert abs(float(c['start_time'])-next(v[2] for v in ts if v[0]==k))<.003
 samples=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(mp4),'-vn','-ar','16000','-ac','1','-f','s16le','-']),'<i2')
 def voiced(t):
  v=samples[round(t[2]*16000):round(t[3]*16000)].astype(float)/32768
  return 20*np.log10(np.mean(v*v)**.5+1e-9)
 db=[voiced(r) for r in ts]
 print('NON-SILENT',len(ts),'intervals dBFS',min(db),max(db),flush=True)
 assert min(db)>-48
 sp.run(['ffmpeg','-v','error','-xerror','-i',str(mp4),'-map','0:v','-f','null','-'],check=True)
 return samples
if __name__=='__main__':
 tracks()
 if '--times' not in sys.argv:
  mux()
  clipvoice=check(dst/'Trace-study-ko.mp4',new,False)
  voice=check(dst/'MSRA26-ko.mp4',full,True)
  # Independent narration windows must align at the start, middle, end and after the splice.
  for name,signal,offset,points in [('insert',clipvoice,start,[2,duration/2,duration-5]),('suffix',None,duration,[start+4,old[-1][3]-12])]:
   for t in points:
    a=round((t+offset)*16000)
    raw=signal[round(t*16000):round(t*16000)+48000] if signal is not None else np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',f'{version}-original.mp4','-t','3','-ac','1','-ar','16000','-f','s16le','-']),'<i2')
    v=voice[a-4000:a+52000].astype(float)
    corr=np.fft.irfft(np.fft.rfft(v,131072)*np.conj(np.fft.rfft(raw.astype(float),131072)))
    lag=(int(np.argmax(corr[:8001]))-4000)/16000
    print('AUDIO SYNC',name,t,lag,flush=True)
    assert abs(lag)<.05
  pts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',str(dst/'MSRA26-ko.mp4')]).decode().splitlines()
  for cuttime in [start,start+duration]:
   gap=min(abs(float(tm.split(',')[0])-cuttime) for tm in pts if tm.strip())
   print('VIDEO CUT',cuttime,gap)
   assert gap<.045
  oldpts=[float(x.split(',')[0]) for x in sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',f'{version}-original.mp4']).decode().splitlines() if x.strip()]
  newpts=[float(x.split(',')[0]) for x in pts if x.strip()]
  marker=min(range(len(oldpts)),key=lambda i:abs(oldpts[i]-start))
  oldtail=oldpts[marker:]
  newtail=newpts[-len(oldtail):]
  drift=max(abs(a+duration-b) for a,b in zip(oldtail,newtail))
  print('SUFFIX FRAMES',len(oldtail),'maximum timestamp delta',drift,flush=True)
  assert drift<.045
  if slo:
   (dst/'Trace-study-ko.mp4').rename(dst/'SLO-study-ko.mp4')
   for lang in ('en','ko'):(dst/f'Trace-study.{lang}.srt').rename(dst/f'SLO-study.{lang}.srt')
  print('VERIFIED LECTURE',len(full),'captions',len(new),'new')

