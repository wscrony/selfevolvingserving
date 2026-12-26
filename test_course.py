"""Exercise lecture steps and interactions. --export writes the default captions and transcript."""
from pathlib import Path
import os,sys,json
from playwright.sync_api import sync_playwright
os.chdir(Path(__file__).resolve().parent)
with sync_playwright() as p:
 opts={'headless':True}
 if os.getenv('BROWSER_BIN'):
  opts.update(executable_path=os.environ['BROWSER_BIN'],args=['--single-process','--no-zygote','--disable-gpu'])
 b=p.chromium.launch(**opts)
 pg=b.new_page(viewport={'width':1280,'height':720},reduced_motion="reduce")
 errors=[];pg.on("pageerror",lambda err: errors.append(str(err)))
 pg.goto(Path("MSRA26.html").resolve().as_uri())
 assert pg.locator("#film").is_visible()
 print(pg.evaluate("lesson.chapters.map(c=>[c.key,c.scenes.length,Math.round(c.end-c.begin)])"))
 if '--export' in sys.argv:
  for stem,region in [('lecture','0,lesson.mainLength'),('appendix','lesson.mainLength')]:
   srt=pg.evaluate('lesson.subtitles(lesson.chapters.slice('+region+'))')
   Path(stem+'.ko.srt').write_text(srt,encoding='utf-8-sig')
  md=pg.evaluate("""()=>{
   let out=['# 에이전트 서빙 강의 대본','기본 입력과 1배속에 맞춘 자막이다. 각 주제에서 입력을 바꾸면 화면의 수치, 대사와 총시간도 바뀐다. 부록은 별도 시간축을 쓴다.'];
   let stamp=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
   for(let c of lesson.chapters){
    if(c.id===lesson.mainLength)out.push('# 부록');
    out.push('## '+stamp(c.begin)+'　'+c.key+' · '+c.title);
    if(c.m)out.push(c.m.ref);
    for(let z of c.scenes){
     out.push('### '+stamp(z.start)+'　'+z.name);
     out.push(z.vars.map(([a,b])=>'- **'+a+'**　'+b).join('\\n'));out.push(z.script)
    }
    let links=new Set();for(let d of D)if(d.key===c.key)for(let k of d.refs)links.add(k);
    out.push('근거 자료 '+c.slide+'쪽부터　'+[...links].filter(k=>DATA.refs[k][1]).map(k=>'['+k+']('+DATA.refs[k][1]+')').join(' · '))
   } return out.join('\\n\\n')
  }""")
  Path('transcript.md').write_text(md+'\n',encoding='utf-8')
 results=pg.evaluate("""()=>{
  let count=0,cases=0,issues=[],matches=0;
  const check=(n,j)=>{
   let a=lesson.chapters[n],z=a.scenes[j];lesson.jump(n,j);
   if(!z||z.start>=z.end||!z.script||z.vars.length<2||!document.querySelector('#ccband').innerText.includes(z.script.slice(0,6)))throw Error(n+'/'+j);
   if(/NaN|undefined|Infinity/.test($('story').innerHTML+$('ccband').innerHTML))throw Error(n+'/'+j+' value');
   let checkBox=(el,box)=>{
    let x=el.getBoundingClientRect(),p=box.getBoundingClientRect();
    if(x.left<p.left-4||x.right>p.right+5||x.bottom>p.bottom+4||x.top<p.top-4)issues.push([n,j,el.tagName,el.textContent.slice(0,28),Math.round(x.right-p.right),Math.round(x.bottom-p.bottom)])
   };
   for(let e of document.querySelectorAll('#story button,#ledger .item b,#newstate h3,#story svg text,#story h2 span,#trail em'))checkBox(e,$('story'));
   for(let e of document.querySelectorAll('#ledger .item b,#trail em,#ccband p,#motion svg text'))checkBox(e,e.closest('.item,#trail,#ccband,#motion'));
   let txt=[...document.querySelectorAll('#story svg text')].map(e=>[e.textContent,e.getBoundingClientRect()]);
   for(let [u,[label,x]] of txt.entries())for(let [l,y] of txt.slice(u+1))if(Math.min(x.right,y.right)-Math.max(x.left,y.left)>3&&Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top)>4)issues.push([n,j,label,l]);
   count++
  };
  for(let n=0;n<lesson.chapters.length;n++){
   let c=lesson.chapters[n],m=c.m;
   for(let j=0;j<c.scenes.length;j++)check(n,j);
   if(!m)continue;
   for(let v of [...m.v,m.fields.map(f=>f[2]),m.fields.map(f=>f[3])]){
    lesson.changeInputs(v,-1,0);cases++;
    for(let j=0;j<c.scenes.length;j++)check(n,j)
   }
   lesson.changeInputs(m.v[0],0,0)
  }
  lesson.jump(0);return {count,cases,issues:[...new Set(issues.map(e=>JSON.stringify(e)))]}
 }""")
 print(json.dumps(results,ensure_ascii=False)[:2100])
 pg.locator('#moviePlay').click();pg.wait_for_function('lesson.time>0.18');pg.locator('#moviePlay').click()
 assert not pg.evaluate('lesson.playing')
 pg.locator('#rate').select_option('3')
 pg.locator('[data-step="4"]').click()
 pg.locator('[data-preset="1"]').click()
 assert '밀려남' in pg.locator('#ledger').inner_text()
 pg.locator('[data-cmd="compare"]').click();pg.locator('[data-result="1"]').click()
 assert '7.3초' in pg.locator('#ledger').inner_text()
 pg.locator('[data-cmd="params"]').click()
 pg.locator('[data-range="2"]').press('Home');pg.locator('#seeResult').click()
 assert '성공' in pg.locator('#ledger').inner_text()
 pg.locator('[data-section="2"]').click()
 pg.locator('[data-chapter="4"]').click();pg.locator('[data-step="7"]').click()
 pg.locator('[data-preset="1"]').click()
 assert 'A 회수' in pg.locator('#ledger').inner_text()
 pg.locator('[data-cmd="script"]').click();pg.locator('.cue[data-step="5"]').click();assert pg.evaluate('lesson.step===5')
 pg.locator('#srcBtn').click()
 assert pg.evaluate("i===17&&document.body.className!=='lecture'")
 pg.locator('#watch').click()
 assert pg.evaluate('lesson.chapter===4')
 pg.keyboard.press('l');assert pg.locator('#pick').input_value()=='AgentServeSim';pg.keyboard.press('Escape');pg.locator('dialog').wait_for(state='hidden')
 pg.evaluate('lesson.seek(lesson.chapters[5].begin-.1)');pg.keyboard.press('Space')
 assert pg.evaluate('lesson.playing'),pg.evaluate('[document.activeElement.id,lesson.time,document.hidden,document.querySelector("dialog").open]')
 pg.wait_for_function("lesson.chapter===5 && lesson.step===0",timeout=4000);pg.keyboard.press('Space')
 pg.evaluate('lesson.seek(lesson.total-.1);lesson.toggle()')
 pg.wait_for_function('!lesson.playing');assert pg.evaluate('lesson.chapter===15')
 pg.locator('[data-section="6"]').click();pg.locator('[data-chapter="16"]').click();assert pg.evaluate('lesson.chapter===16')
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate('lesson.jump(4,7)');assert pg.locator('#ccband').is_visible()
 assert pg.evaluate("document.querySelector('#film').scrollWidth<=391")
 assert not errors,errors
 assert not results['issues'],results['issues'][:5]
 print('PASS · player, branches, comparison, script search, chapter boundary, sources, end of lecture and mobile width')
 b.close()
