"""A time-based comparison of four decision boundaries. No paper runtime is invoked."""
from pathlib import Path
import sys,functools,json,subprocess,math,os
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parent
os.chdir(base.parent)
out=Path("comparison")
scenes=json.loads((base/"race.json").read_text())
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
def clock_chart(key,h,p):
 n=20 if key=='short' else 190
 delay=.20 if key=='delta' or key=='band' and h==0 else .21 if key=='band' else 0.
 a=.1+n/100
 length=1+delay+a
 lx=278;scale=310
 def X(v):return lx+v*scale
 labels=[('A first',[('A',a),('B',1.)]),('B first',[('B',1.),('R',delay),('A',a)])]
 text(70,198,f'A writes {n} tokens',25,ink,1)
 text(1530,198,'B first adds %.2f s to reload A'%delay if delay else 'Both reports are correct',24,muted,0,'rm')
 for j in range(4):
  rule(X(j),260,X(j),432,line,1)
  text(X(j),456,f'{j} s',21,muted,0,'mm')
 for t,s in [(1.4,'B due 1.40'),(3.2,'A due 3.20')]:
  text(X(t),236,s,22,red,1,'mm')
  for y in range(256,440,13):rule(X(t),y,X(t),y+6,red,2)
 for i,(tag,bars) in enumerate(labels):
  active=min(h,1)
  if key=='long':active=max(0,h-1)
  if key in ('band','delta'):active=1 if h else 0
  # Animate the two reports along one real clock.
  wait=i>active and key in ('short','long','tie')
  run=p if i==active and not (h==2 and key in ['short','tie','delta','band']) else 1
  if key=='long' and h==1:run=1
  if key in ('delta','band') and h<=1:run=p
  y=281+i*92
  text(72,y+27,tag,30,ink,1)
  rect(lx,y,scale*3.4,56,fog)
  elapsed=0;ends={}
  for name,t in bars:
   if not t:continue
   left=X(elapsed);w=scale*t
   covered=clamp((run*length-elapsed)/t) if not wait else 0
   rect(left,y,w*covered-1,56,colors[name])
   if covered*w>51:text(left+w*covered/2,y+28,name,24,'white',1,'mm')
   elapsed+=t;ends[name]=elapsed
  if not wait and run<1:
   x=X(min(elapsed,run*length));rule(x,y-6,x,y+61,ink,3);dot(x,y-7,ink,5)
  if not wait and run>=.999:
   ok=int(ends['A']<=3.20001)+int(ends['B']<=1.40001)
   text(1530,y+14,f'{ok} / 2 on time',26,green if ok==2 else red,1,'rm')
   text(1530,y+47,'A %.2f   B %.2f'%(ends['A'],ends['B']),21,muted,0,'rm')
 for t in [1.4,3.2]:
  for y in range(261,434,13):rule(X(t),y,X(t),y+6,red,3)
def pair_chart(key,h,p):
 q={'sym2':('Finish of report B  /  seconds',[('On Large after A',3),('On Medium alone',1.2)],3.4,1.4),
 'sh':('Finish of report B  /  seconds',[('R1 after A',3),('R2 after other work',5)],5.5,1.4),
 'ag':('Lower score runs first',[('A · protected',600),('B · unprotected',1060)],1200,0),
 'ag2':('Mean remaining time  /  seconds   •   '+('20' if not h else '190')+' tokens for A',[('A first',.8 if not h else 2.5),('B first',1.15 if not h else 2.)],2.8,0),
 'cost':('GPU time  /  seconds',[('A · protected',.3),('B · unprotected',1.)],1.15,0),
 'sh2':('Mean time to first token across 100 calls  /  seconds',[('Predicted',.5022),('Observed',.5192)],.58,0),
 'real':('Live experiment  /  output tokens per second',[('Frozen policy',12437),('Live updates',18170)],20200,0),
 'rank':('Role change cost  /  '+('2 s' if h==0 else '6.2 s')+'     •     Output tokens per second',[('Evolving Infra',862 if not h else 852.3),('RSI-Scale',854.4 if not h else 852.8)],890,0)}
 head,items,maximum,due=q[key]
 text(70,202,head,27,muted,1)
 if key=='rank':text(1520,202,'RSI-Scale gap   '+('−7.6' if h==0 else '+0.5'),26,red if h==0 else green,1,'rm')
 for i,(label,value) in enumerate(items):
  x=395;y=266+97*i
  text(70,y+29,label,28,ink,1)
  rect(x,y,935,56,fog)
  if key in ('rank','ag2','real','sh2','sh'):
   amt=p if h<2 else 1
  else:amt=p if i==h else (1 if i<h else 0)
  w=935*value/maximum*amt
  rect(x,y,w,56,(red if value>due else green) if due else (green,blue)[i])
  if w and key=='cost':
   w0=935*(.1 if i==0 else .8)/maximum
   rect(x,y,min(w,w0),56,muted)
   if min(w,w0)>110:text(x+min(w,w0)/2,y+28,'Read',22,'white',1,'mm')
   if w-w0>110:text(x+(w+w0)/2,y+28,'Write',22,'white',1,'mm')
  if amt>.95:text(1525,y+28,f'{value:,.0f}' if maximum>1000 else str(value),32,ink,1,'rm')
 if due:
  xx=395+935*due/maximum;rule(xx,244,xx,440,red,3);text(xx,458,'B due at 1.40 s',22,red,1,'mm')
def edge(h,p):
 text(72,204,'A output length',26,muted,1)
 text(1528,204,'B finishes at 1.10 + n / 100 seconds',26,muted,0,'rm')
 n=round(20+10*p) if h==0 else 30 if h==1 else 30+p
 for j in range(17):
  x=80+85*j
  c=(green if j<=10 else red) if 20+j<=n+.0001 else '#d0cdbf'
  rect(x,265,75,63,c)
  text(x+38,296,j+20,25,'white' if c!='#d0cdbf' else muted,1,'mm')
 xx=80+85*(n-20)+37
 dot(xx,351,ink,8);rule(xx,341,xx,360,ink,3)
 rule(1007,241,1007,370,red,3)
 text(1000,230,'30 allowed',23,green,1,'rm')
 text(1019,230,'31 late',23,red,1)
 text(75,412,'Report B',30,ink,1)
 text(1525,411,'%.2f s    /    %s'%(1.10+n/100,'On time' if n<=30 else 'Late'),43,green if n<=30 else red,1,'rm')
def evidence(key,h,p):
 if key=='agdata':
  text(70,202,'Change in mean completion time versus LRU + FCFS',25,muted,1)
  text(1525,202,'Negative is faster',24,green,1,'rm')
  for i,(name,val) in enumerate([('Pressure-aware + FCFS',.4),('LRU + PLAS',-3.9),('Pressure-aware + PLAS',-5.)]):
   y=258+i*73
   text(70,y+19,name,26,ink,1);rule(1190,y-10,1190,y+53,ink)
   w=val*130*(1 if i<h else p if i==h else 0)
   rect(min(1190+w,1190),y,abs(w),42,red if w>0 else green)
   if w:text(1525,y+20,'%+.1f%%'%val,29,red if w>0 else green,1,'rm')
 else:
  text(70,202,'Task completion time  /  seconds',26,muted,1)
  text(1525,202,'Mean in teal     •     95th percentile in red',25,muted,0,'rm')
  for i,(name,m,q) in enumerate([('Medium load',34,128),('Heavy load',57,212)]):
   y=284+i*105
   text(70,y,name,28,ink,1)
   rule(330,y,1440,y,line,3)
   v=p if h==i else 1 if i<h else 0
   if v:
    for val,col in [(q,red),(m,green)]:
     x=330+val*5*v;dot(x,y,col,15)
     if v>.9:text(x,y-36,str(val)+' s',25,col,1,'mm')

def splitflow(key,h,p):
 common={
 'jobs':('Tests finish','A   /   parser','3.20 s left','B   /   release','1.40 s left','One GPU slot'),
 'sym':('Plan once','A   /   parser','Large','B   /   release','Large','Queue forms'),
 'switch':('Actual log','Router 1','V1  →  V2','Router 2','V1  →  V2','B can be late'),
 'gate':('Rate ratio','Input A, B','1.0667','Input B, A','1.0667','B on time: 0%'),
 'rs':('Candidate','Valid work','Backlog','Unseen orders','Rates ≥ 1','Beat best seed')}
 a,b,c,e,f,g=common[key]
 pts=[(235,339),(800,264),(800,410),(1365,339)]
 for i,j in [(0,1),(0,2),(1,3),(2,3)]:
  x,y=pts[i];xx,yy=pts[j];x+=165;xx-=165
  rule(x,y,xx,yy,line,3)
  if (h<2 and j==h+1) or (h==2 and j==3):
   rule(x,y,lerp(x,xx,p),lerp(y,yy,p),green,4);dot(lerp(x,xx,p),lerp(y,yy,p),red,11)
 for i,(u,v) in enumerate([(a,'Input'),(b,c),(e,f),(g,'Result')]):
  x,y=pts[i]
  active=i==h+1
  rect(x-165,y-55,330,110,green if active else wash if i<=h else fog)
  text(x,y-17,u,30,'white' if active else ink,1,'mm',309)
  text(x,y+23,v,24,'white' if active else muted,0,'mm',310)
def batches(h,p):
 text(70,209,'Repeat across a continuously backlogged stream',26,muted,1)
 for i,(tag,fst,sec) in enumerate([('A first','A','B'),('B first','B','A')]):
  y=270+i*108;text(73,y+27,tag,28,ink,1)
  for j in range(4):
   x=278+j*307
   amt=clamp(p*4-j)
   for tok,x0,w in [(fst,0,90 if i else 180),(sec,108 if i else 180,180 if i else 90)]:
    rect(x+x0,y,w-1,53,fog)
    rect(x+x0,y,max(0,min(w,amt*288-x0)-1),53,colors[tok])
    if amt>.94:text(x+x0+w/2,y+27,tok,24,'white',1,'mm')
   if i:rect(x+90,y,18*amt,53,gold)
   if amt>.96:text(x+135,y+74,('B late' if i==0 else 'Both on time') if h==2 else 'Pair '+str(j+1),21,(green if i else red) if h==2 else muted,1,'mm')
def concepts(key,h,p):
 labs={
 'map':[('SymbioSys','Plan the work'),('AgentServeSim','Test the order'),('ShadowSched','Select a server'),('RSI-Scale','Admit and deploy')],
 'shdata':[('5 minutes','One average'),('6 hours','72 windows'),('8% limit','Mean error'),('Burst case','48% error')],
 'limits':[('Decision time','Prove a bound'),('Fairness','No starvation'),('Hardware','Adapt online'),('Engine','Manage KV jointly')],
 'recap':[('Plan','Recheck load'),('Replay','Vary outputs'),('Route','Check capacity'),('Deploy','Check deadlines')],
 'test':[('Hold out','New workloads'),('Execute','Check answers'),('Count','All arrivals'),('Decide','Meet targets')]}[key]
 active={'map':[1,3,3],'shdata':[1,2,3],'limits':[1,2,3],'recap':[0,2,3],'test':[0,2,3]}[key]
 start=0 if h==0 else active[h-1];end=active[h]
 rule(202,323,1395,323,line,4)
 rule(202,323,202+lerp(start,end,p)*396,323,green,5)
 for j,(a,b) in enumerate(labs):
  x=202+396*j;col=green if j<=end else muted
  dot(x,323,col,12)
  text(x,266,a,34,col,1,'mm',322)
  text(x,390,b,30,ink if j<=end else muted,0,'mm',336)
 dot(202+lerp(start,end,p)*396,323,red,14)
def frame(i,h,p):
 global im,d
 sc=scenes[i];key=sc['key'];rows=sc['rows']
 im=Image.new('RGB',(1600,900),paper);d=ImageDraw.Draw(im)
 text(66,52,sc['scope'],31,green,1)
 text(1532,52,sc['tag'],25,red,1,'rm')
 rule(67,87,1532,87,line)
 text(66,132,sc['title'],51,ink,2,width=1460)
 if key in ('short','long','tie','delta','band'):clock_chart(key,h,p)
 elif key in ('sh','sh2','cost','sym2','ag','ag2','rank','real'):pair_chart(key,h,p)
 elif key in ('agdata','symdata'):evidence(key,h,p)
 elif key in ('jobs','sym','rs','switch','gate'):splitflow(key,h,p)
 elif key=='edge':edge(h,p)
 elif key=='load':batches(h,p)
 else:concepts(key,h,p)
 for j,(label,summary,_,_) in enumerate(rows):
  y=492+78*j
  if j==h:
   rect(67,y,1466,75,wash);rect(67,y,6,75,green)
  rule(67,y,1533,y,line,1)
  text(88,y+38,'0'+str(j+1),21,muted)
  text(144,y+38,label,26,green if j==h else muted if j>h else ink,1,width=295)
  if j<=h:text(470,y+38,summary,28,ink,0,width=1042)
 rule(67,731,1533,731,line)
 text(67,765,sc['ref'],22,muted,width=1230)
 text(1530,765,'Comparison   /   %02d of %02d'%(i+1,len(scenes)),21,green,1,'rm')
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
  animated=scenes[i]['key'] in ('long','short','tie','delta','band','edge','load','sym','switch','jobs')
  n=38 if animated else 17
  for j in range(n+1):
   p=j/n
   p=p if animated else 1-(1-p)**3
   z=frame(i,h,p)
   target=f'{k:03}-{j:02}.png'
   z.save(frames/target,compress_level=1)
   if k==0 and j==n:z.save(out/'case-cover.jpg',quality=94)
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
 subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-f','concat','-safe','0','-i',str(frames/'frames.txt'),'-i',str(out/'voice.wav'),'-fps_mode','vfr','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-bf','0','-g','12','-c:a','aac','-b:a','98k','-metadata:s:a:0','language=kor','-movflags','+faststart',str(out/'Four-methods-ko.mp4')],check=True)
if __name__=='__main__':run()
