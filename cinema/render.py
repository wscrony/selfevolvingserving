"""Make an MP4 of the 63 original slides. Use dub.py for the full walkthrough or voice.py for the original cut."""
from pathlib import Path
import io,json,os,sys,subprocess,math
from PIL import Image,ImageFont,ImageDraw
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
dest=ROOT/'rendered'
frames=ROOT/'video_frames'
frames.mkdir(exist_ok=True)
deck=json.loads(Path('data.json').read_text())['deck']
times=json.loads((dest/'timeline.json').read_text())
extended=len(times[0])>6
edition=any(len(row)>10 for row in times)
if edition:
 from edition import panels
 assert sum(len(t)>10 and t[8]==0 for t in times)==len(panels)
if extended:
 assert len({(t[6],t[7]) for t in times if t[6] is not None and len(t)==10})==253
assert len(set(t[0] for t in times))==len(deck)==63
assert all(abs(a[3]-b[2])<.003 for a,b in zip(times,times[1:]))
short='--test' in sys.argv
stop=times[-1][3]
if short:
 times=times[:20]
 stop=times[-1][3]
tracks=[[],[]]
font_path=next(p for p in ['/System/Library/Fonts/Supplemental/Arial.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'] if Path(p).is_file())
font=ImageFont.truetype(font_path,35)
def subtitle(en):
 words=en.strip().split()
 width=font.getlength
 if width(en)<1430:return [en]
 splits=[(' '.join(words[:i]),' '.join(words[i:])) for i in range(1,len(words))]
 a,b=min(splits,key=lambda pair:abs(width(pair[0])-width(pair[1]))+(0 if pair[0][-1] in ',.;?!' else 45))
 assert max(width(a),width(b))<1510,en
 return [a,b]
def add_art(f,en,idx,start):
 lines=subtitle(en)
 im=f.copy()
 dr=ImageDraw.Draw(im)
 dr.rectangle((0,800,1600,900),fill='#151719')
 dr.multiline_text((800,847),'\n'.join(lines),fill='white',font=font,anchor='mm',align='center',spacing=8)
 target=frames/('%05d.png'%idx)
 im.save(target,compress_level=1)
 tracks[0].append((start,target.name))
def run(*args):
 subprocess.run(list(args),check=True)
with sync_playwright() as p:
 opts={'headless':True,'args':['--disable-gpu','--disable-dev-shm-usage']}
 if os.getenv('BROWSER_BIN'):
  opts.update(executable_path=os.environ['BROWSER_BIN'],args=['--single-process','--no-zygote','--disable-gpu'])
 b=p.chromium.launch(**opts)
 pg=b.new_page(viewport={'width':1280,'height':720},device_scale_factor=1.25,reduced_motion='reduce')
 errors=[]
 pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto(Path('MSRA26.html').resolve().as_uri()+'#1-1')
 pg.add_style_tag(content="""
 body{background:var(--paper)}
 #film,#bar,#exp{display:none!important}
 main#stage{transform:scale(.903) translate(-50%,-50%);top:322px}
 #stage .ref{width:1160px!important}
 *{animation:none!important;transition:none!important}
 .r14{position:absolute;top:200px;left:60px;width:1160px;font:27px/1.4 Arial}
 .r14 p{font-size:25px;margin:10px 0 24px;padding:15px 0;border-bottom:1px solid #aaa}
 """)
 if extended:
  pg.add_style_tag(path='cinema/walk.css')
  pg.add_script_tag(path='cinema/walk.js')
 if edition:
  pg.add_style_tag(path='cinema/pipe.css')
  pg.evaluate("p=>window.policyPanels=p",panels)
  pg.add_script_tag(path='cinema/pipe.js')
 pg.evaluate("document.fonts.ready")
 idx=0
 previous=None
 chapter=0
 for n,(slide,step,t,end,en,ko,*extra) in enumerate(times):
  cid,scene,h,length=extra[:4] if extended else (None,None,0,1)
  supplement=(not extended and slide==52 and 'R14' in en)
  frame=(slide,step,cid,scene,h if cid is not None else 0,en if supplement else '')
  if slide!=chapter:
   chapter=slide
   print('Slide',slide,round(t,2),flush=True)
   tracks[1].append((t,slide,deck[slide-1]['title']))
  if frame!=previous:
   anim=None
   if edition and len(extra)>4:
    anim=pg.evaluate('a=>flowFrame(...a)',[cid,scene,h])
   elif extended:
    if edition:pg.evaluate('flowFrame(null)')
    pg.evaluate("a=>walkFrame(a)",[slide,cid,scene,h,length])
   if cid is None:pg.evaluate("""([slide,step,extra])=>{
    draw(slide-1,step);
    if(extra){
     const measured=extra.includes('GPU');
     document.querySelector('.wherefrom').textContent=measured?'OUR EXPERIMENT · R14 GPU':'OUR SIMULATION · R14';
     document.querySelector('.title').textContent=measured?'What does overlap save on one GPU?':'Can a shorter wait hide fewer timely answers?';
     document.querySelector('.sub').textContent=measured?'Transfer and computation share one A40. We use 6,144 synthetic tokens.':'Our follow-up uses 5,000 TraceBench arrivals with the gaps divided by eight.';
     document.querySelector('.matrix,.stage,.flow').remove();
     const x=document.createElement('div');x.className='r14';
     x.innerHTML=measured?'<b>Reading 336 MiB</b><p>Read alone &nbsp; 17.845 ms &nbsp; · &nbsp; With competing writes &nbsp; 31.927 ms</p><b>Total elapsed time, including computation</b><p>Sequential &nbsp; 68.786 ms &nbsp; · &nbsp; Overlapped &nbsp; 39.777 ms</p>':'<b>Timely completions across all arrivals</b><p>Tokens 2K &nbsp; 3,844 &nbsp; · &nbsp; Pair &nbsp; 3,219 &nbsp; · &nbsp; Difference &nbsp; −625</p><b>Return wait at the 99th percentile</b><p>Tokens 2K &nbsp; 0.613 s &nbsp; · &nbsp; Pair &nbsp; 0.259 s</p>';
     $('slide').append(x);
     document.querySelector('.answer').textContent=measured?'An individual read can slow down while the whole task finishes sooner.':'Pair admitted fewer requests. Count all arrivals when comparing the policies.';
     document.querySelector('.ref').textContent='Relay R14 · Our unpublished follow-up. The metrics differ from R6.';
    }
   }""",[slide,step,en if supplement else ''])
   img=Image.open(io.BytesIO(pg.screenshot(animations='disabled'))).convert('RGB')
   assert img.size==(1600,900)
   if not previous:
    img.crop((0,0,1600,800)).save(dest/'poster.jpg',quality=94)
   if anim and not anim.get('book'):
    # Follow a request across the diagram and reveal rows in order.
    box=lambda x:round(1.25*x)
    y1,y2=box(anim['top']),box(anim['bottom'])
    pts=anim['ticks']
    endpt=anim['stop']
    first=0 if not h else max(0,round(h*3/length))
    first=min(first,endpt-1)
    for j in range(9):
     progress=1-(1-(j+1)/10)**2
     fr=img.copy()
     dr=ImageDraw.Draw(fr)
     dr.rectangle((box(53),y1,box(1230),y2-1),fill='#faf9f5')
     fy=y1+int((y2-y1)*min(1,progress*1.12))
     if fy>y1:fr.paste(img.crop((box(53),y1,box(1230),fy)),(box(53)+round(21*(1-progress)),y1))
     if len(pts)==3:
      y=box(anim['offset']+(6 if h==0 else 63))
      dr.rectangle((box(224+880*progress),y,box(1104),y+box(39)),fill='#f0eee8')
     else:
      z=first+(endpt-first)*progress
      a=int(z)
      u=z-a
      x1,r1=pts[a]
      x2,r2=pts[a+1]
      x=box(54+x1+(x2-x1)*u)
      y=box(anim['offset']+r1+(r2-r1)*u)
      dr.ellipse((x-9,y-9,x+9,y+9),fill='#983446',outline='white',width=2)
     add_art(fr,en,idx,t+j*.08)
     idx+=1
    t+=.72
   elif previous and previous[0]==slide and previous[2]==cid and not supplement and (cid is None or scene==previous[3] or scene.startswith('p') or (scene.isdigit() and int(scene)>0)):
    # Move attention from one calculation to the next. Captions change at the voice boundary.
    for q,mix in enumerate((.15,.45,.78)):
     add_art(Image.blend(last,img,mix),en,idx,t+q*.08)
     idx+=1
    t+=.24
   previous=frame
   last=img
  add_art(img,en,idx,t)
  idx+=1
 assert not errors,errors
 b.close()
seq=tracks[0]
with open(frames/'frames.txt','w') as out:
 for i,(start,f) in enumerate(seq):
  end=seq[i+1][0] if i+1<len(seq) else stop
  length=round(end*25)-round(start*25)-(2 if i+1==len(seq) else 0)
  while length>0:
   # Duplicate during holds for predictable video seeking on mobile players.
   piece=min(length,25)
   out.write("file '"+f+"'\nduration %.2f\n"%(piece/25))
   length-=piece
 out.write("file '"+seq[-1][1]+"'\n")
with open('chapters.ffmeta','w') as out:
 out.write(';FFMETADATA1\ntitle=Self-Evolving Scheduling for Agentic AI\n')
 for i,(start,num,title) in enumerate(tracks[1]):
  end=tracks[1][i+1][0] if i+1<len(tracks[1]) else stop
  out.write('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%02d · %s\n'%(round(start*1000),round(end*1000),num,title))
target=str(dest/'MSRA26-ko.mp4')
run('ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(frames/'frames.txt'),'-i','lecture.wav','-i','chapters.ffmeta','-map','0:v','-map','1:a','-map_chapters','2','-map_metadata','2','-t',str(stop),'-fps_mode','vfr','-vcodec','libx264','-pix_fmt','yuv420p','-crf','16','-bf','0','-preset','veryfast','-g','12','-c:a','aac','-b:a','98k','-ar','44100','-metadata:s:a:0','language=kor','-movflags','+faststart',target)
info=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_streams','-show_chapters','-show_format','-of','json',target]))
v,a=info['streams'][:2]
assert v['codec_name']=='h264' and a['codec_name']=='aac' and len(info['chapters'])==len(tracks[1])
assert abs(float(v['duration'])-float(a['duration']))<.2
assert abs(float(a['duration'])-stop)<.2
print('Finished',stop,Path(target).stat().st_size,'bytes')
if not short:
 run('ffmpeg','-v','error','-xerror','-i',target,'-map','0:v','-map','0:a','-f','null','-')

