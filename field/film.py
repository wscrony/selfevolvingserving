"""Animated measurements of the four experiments. No paper runtime is invoked."""
from pathlib import Path
import sys,functools,json,subprocess,math,os
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
os.chdir(base.parent)
out=Path("measurement")
live='--live' in sys.argv
slo='--slo' in sys.argv or live
scenes=json.loads((base/("slo/live_script.json" if live else "slo/script.json" if slo else "script.json")).read_text())
timeline=json.loads((out/'timeline.json').read_text())
paper='#faf9f5';ink='#272a27';muted='#66655f';line='#d2cec3';green='#125d59';red='#932e45';gold='#9d630f';wash='#e1eeea';rose='#f4e2e4';blue='#395d85';fog='#eeeae1'
colors={'A':green,'B':blue,'R':gold}
@functools.lru_cache(None)
def font(kind,size):
 local=['Arial.ttf','Arial Bold.ttf','Georgia.ttf'][kind]
 prod=['LiberationSans-Regular.ttf','LiberationSans-Bold.ttf','LiberationSerif-Regular.ttf'][kind]
 fp=Path('/System/Library/Fonts/Supplemental')/local
 if not fp.exists():fp=Path('/usr/share/fonts/truetype/liberation2')/prod
 return ImageFont.truetype(str(fp),size)
def text(x,y,t,size=28,c=ink,k=0,align='lm',width=None):
 t=str(t)
 if width:
  while size>18 and font(k,size).getlength(t)>width:size-=1
  assert font(k,size).getlength(t)<=width+1,(size,t)
 d.text((int(x),int(y)),t,font=font(k,size),anchor=align,fill=c)
def rect(x,y,w,h,c):
 if w>0 and h>0:d.rectangle((int(x),int(y),int(x+w),int(y+h)),fill=c)
def rule(x,y,a,b,c=line,w=2):d.line((int(x),int(y),int(a),int(b)),fill=c,width=w)
def dot(x,y,c,r=9):d.ellipse([x-r,y-r,x+r,y+r],fill=c)
def lerp(a,b,u):return a+(b-a)*u
def clamp(u):return max(0,min(1,u))
def arrow(x,y,x2,c):
 rule(x,y,x2,y,c,3);d.polygon([(x2-13,y-8),(x2,y),(x2-13,y+8)],fill=c)
curve=json.loads((base/'rsi/trajectory.json').read_text())
call_lengths=json.loads((base/'gpu/all_sizes.json').read_text())['FreeInference'][48:64]
def measurement(sc,h,p):
 chart=sc['chart']
 mode=chart[0]
 text(70,198,('Full rate and mean time vs. FIFO. Transferred uses the FreeInference policy without local selection.' if mode=='cohorts' and 'mbpp' in json.loads((base/'gpu/summary.json').read_text()) else chart[1]),25,muted,1,width=1456)
 if mode=='curve':
  # Left graph draws every event through seed completion, right graph the full run.
  for panel,start,end,peak,label in [(0,92,697.381,14000,'At the original finish'),(1,846,curve[-1][0],110000,'Until the last job')]:
   if panel>h:continue
   width=602
   def point(t,v):return start+width*t/end,425-151*v/peak
   text(start,252,label,24,ink,1)
   rule(start,425,start+width,425,muted)
   text(start,450,'0',21,muted)
   text(start+width,450,f'{end:,.0f} s',21,muted,align='rm')
   until=end*(p if h==panel else 1.)
   for col,color,tag in [(2,green,'Switched'),(1,red,'Seed')]:
    pts=[point(t[0],t[col]) for t in curve if t[0]<=until]
    if len(pts)>1:d.line(pts,color,4)
    if pts:dot(*pts[-1],color,5)
   if panel==0:
    for y,num,c in [(286,'12,559',green),(349,'6,888',red)]:
     text(start+width+12,y,num,23,c,1)
   elif h==2:text(start+width-15,375,'No deficit at any time',24,green,1,'rm')
  text(1490,251,'Switched',21,green,1,'rm')
  text(1350,251,'Seed',21,red,1,'rm')
  return
 if mode=='batch':
  def pos(idx,row):return 337+idx*72+idx//4*30,305+row*111
  v=sorted(range(16),key=lambda i:call_lengths[i][0])
  for i in range(4):
   x=pos(4*i,0)[0]
   text(x+138,248,'Batch '+str(i+1),24,muted,1,'mm')
  for row,name in enumerate(['FIFO','Short first']):
   if row>h:continue
   text(68,pos(0,row)[1],name,27,ink,1)
   for i in range(16):
    before,y=pos(i,row)
    x=lerp(before,pos(v.index(i),row)[0],p if h==1 else 1.) if row else before
    rect(x,y-30,65,57,red if i==1 else wash)
    text(x+32,y-2,str(i+33),25,'white' if i==1 else green,1,'mm')
    rect(x,y+31,65*call_lengths[i][0]/23127,6,red if i==1 else green)
  if h==2:
   arrow(400,359,1370,red)
   rect(640,340,485,38,paper)
   text(882,359,'Call 34 waits behind three batches',22,red,1,'mm')
  return
 if mode=='cohorts':
  table=json.loads((base/'gpu/summary.json').read_text())
  for x,n in zip([70,390,650,898,1138,1333,1470],['Workload','Rule','Decision','Full rate','Mean time','>2×','<½×']):
   text(x,242,n,22,muted,1)
  for j,(k,r) in enumerate(table.items()):
   y=282+j*42
   if j%2==0:rect(66,y-20,1466,40,'#eeece5')
   tag={'tau2_airline':'Airline','tau2_retail':'Retail','nl2bash':'NL2Bash','mbpp':'MBPP'}.get(k,k)
   live=r['gate'] not in ('fifo','transfer')
   text(70,y,tag+'   ·   '+str(r['n']),24,ink,1)
   text(390,y,r['probe'].title()+' first',24)
   if h==0 and p<(j+1)/len(table):continue
   text(650,y,'Transferred' if r['gate']=='transfer' else 'Approved' if live else 'Held',24,green if live else gold,1)
   if h>=1:
    text(898,y,'%+.2f%%'%r['full_pct'],24,ink,1)
    text(1138,y,'%+.2f%%'%(100*(r['after']/r['before']-1)),24,ink,1)
   if h==2:
    text(1340,y,r['twice'],24,red,1)
    text(1482,y,r['half'],24,green,1)
  return
 if slo and sc['key']=='slo07':
  for j,(lbl,val,display,*_) in enumerate(chart[2]):
   y=248+j*77
   text(68,y+23,lbl,27,ink,1,width=348)
   rect(440,y,855,46,fog)
   rule(868,y-5,868,y+51,muted,2)
   if h<j:continue
   w=390*val/10.56*(p if j==h else 1)
   c=green if j==0 else red
   rect(868 if not j else 868-w,y,w,46,c)
   text(1531,y+24,display,29,c,1,'rm')
  return
 if mode=='signed':
  top=max(abs(t[1]) for t in chart[2])
  for j,(lbl,val,display) in enumerate(chart[2]):
   y=248+j*77
   text(68,y+23,lbl,27,ink,1,width=348)
   rect(440,y,855,46,fog)
   rule(868,y-5,868,y+51,muted,2)
   if h<j:continue
   w=390*abs(val)/top*(p if j==h else 1)
   c=green if val>=0 else red
   rect(868 if val>=0 else 868-w,y,w,46,c)
   text(1531,y+24,display,29,c,1,'rm')
  return
 if mode=='waves':
  for j,tag in enumerate(['Simultaneous','Space the waves','Record tokens']):
   y=254+76*j
   text(68,y+23,tag,27,ink,1,width=320)
   rule(417,y+22,1453,y+22,line,2)
   if h<j:continue
   u=p if j==h else 1.
   for g in range(4):
    x=425+g*(148 if j==0 else 279)
    if j<2:
     for k in range(4):
      if u*16+0.1<4*g+k:continue
      rect(x+k*32,y,28,45,[green,blue,gold,muted][g])
      text(x+k*32+14,y+22,str(g*4+k+1),18,'white',1,'mm')
    else:
     length=clamp(4*u-g)
     rect(x,y+13,172*length,17,wash)
     if length>0:dot(x,y+22,blue,10)
     for k in range(1,10):
      if length*10>=k:dot(x+18*k,y+22,green,5)
  return
 if mode=='flow':
  for j,(label,detail) in enumerate(chart[2]):
   x=68+j*500;c=ink if j<=h else muted
   if j<h:arrow(x-91,331,x-27,green)
   if j==h:rect(x,258,405*p,8,green)
   text(x,331,label,51,green if j==h else c,2,width=405)
   if j<=h:text(x,402,detail,26,c,0,width=410)
  return
 if mode=='time':
  # Paired timelines, with the same external cutoff on both.
  x0=308;scale=990/chart[2];due=x0+scale*chart[3]
  for j,(label,a,b) in enumerate(chart[4]):
   y=242+j*67 if len(chart[4])==3 else 264+j*93
   text(67,y+27,label,26,ink,1,width=227)
   rect(x0,y,990,54,fog)
   v=0 if j>h else b*(p if j==h else 1)
   rect(x0,y,scale*min(a,v),54,'#c9b9a0')
   rect(x0+a*scale,y,scale*(v-a),54,red if b>chart[3] else green)
   if v==b:text(1529,y+27,('%g'%b)+' s',29,ink,1,'rm',207)
  for y in range(238,427,14):rule(due,y,due,y+7,red,3)
  text(due,452,'Budget  %g s'%chart[3],21,red,1,'mm')
  return
 vals=chart[2]
 top=max(abs(float(v[1])) for v in vals) or 1
 for j,(title,value,display,*tone) in enumerate(vals):
  y=248+j*(77 if len(vals)==3 else 100)
  text(68,y+23,title,27,ink,1,width=348)
  c={'bad':red,'warn':gold,'base':blue}.get(tone[0] if tone else '',green)
  rect(440,y,855,46,fog)
  if h<j:continue
  w=855*abs(value)/top*(p if j==h else 1)
  rect(440,y,w,46,c)
  text(1531,y+24,display,29,c,1,'rm',217)
def frame(i,h,p):
 global im,d
 sc=scenes[i];key=sc['key'];rows=sc['rows']
 im=Image.new('RGB',(1600,900),paper);d=ImageDraw.Draw(im)
 text(66,52,sc['scope'],31,green,1)
 text(1532,52,sc['tag'],25,red,1,'rm')
 rule(67,87,1532,87,line)
 text(66,132,sc['title'],51,ink,2,width=1460)
 measurement(sc,h,p)
 for j,(label,summary,_,_) in enumerate(rows):
  y=492+78*j
  if j==h:
   rect(67,y,1466,75,wash);rect(67,y,6,75,green)
  rule(67,y,1533,y,line,1)
  text(88,y+38,'0'+str(j+1),21,muted)
  text(144,y+38,label,26,green if j==h else muted if j>h else ink,1,width=295)
  if j<=h:text(470,y+38,summary,28,ink,0,width=1042)
 rule(67,731,1533,731,line)
 text(67,765,sc['ref'],22,muted,width=1165 if live else 1230)
 text(1530,765,'Experiments   /   %02d of %02d'%(i+1,len(scenes)),21,green,1,'rm')
 rect(0,800,1600,100,'#171a1b')
 en=rows[h][3];f=font(0,35)
 if f.getlength(en)>1448:
  w=en.split();mix=[(' '.join(w[:n]),' '.join(w[n:])) for n in range(1,len(w))]
  u,v=min(mix,key=lambda z:abs(f.getlength(z[0])-f.getlength(z[1])))
  for l,y in [(u,827),(v,869)]:text(800,y,l,35,'white',0,'mm',1490)
 else:text(800,850,en,35,'white',0,'mm')
 return im
def run():
 if '--proof' in sys.argv:
  for i,sc in enumerate(scenes):
   for j in range(3):frame(i,j,1)
   im.resize((800,450)).save(out/(sc['key']+'.png'))
  return
 frames=out/'frames'
 frames.mkdir(exist_ok=True)
 seq=[]
 for k,row in enumerate(timeline):
  i,h=divmod(k,3)
  start,end=round(25*row[2]),round(25*row[3])
  animated=True
  n=38 if animated else 17
  for j in range(n+1):
   p=j/n
   p=p if animated else 1-(1-p)**3
   z=frame(i,h,p)
   target=f'{k:03}-{j:02}.png'
   z.save(frames/target,compress_level=1)
   if k==0 and j==n:z.save(out/'study-cover.jpg',quality=94)
   t=start+round(j*(1.36 if animated else 1.5))
   seq.append((t,target))
  if h==2:print('Scene',i+1,scenes[i]['key'],flush=True)
 stop=round(timeline[-1][3]*25)
 with (frames/'frames.txt').open('w') as fh:
  for i,(s,f) in enumerate(seq):
   length=(seq[i+1][0] if i+1<len(seq) else stop-1)-s
   assert length>=1
   while length:
    piece=min(length,24)
    fh.write("file '%s'\nduration %.2f\n"%(f,piece/25))
    length-=piece
  fh.write("file '%s'\n"%seq[-1][1])
 subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-f','concat','-safe','0','-i',str(frames/'frames.txt'),'-i',str(out/'voice.wav'),'-fps_mode','vfr','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-bf','0','-g','12','-c:a','aac','-b:a','98k','-metadata:s:a:0','language=kor','-movflags','+faststart',str(out/'Trace-study-ko.mp4')],check=True)
if __name__=='__main__':run()
