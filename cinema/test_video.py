"""Exercise every chapter address and the links between video, slides and calculator."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os
root=Path(__file__).resolve().parents[1]
os.chdir(root)
timeline=json.loads(Path("rendered/timeline.json").read_text())
code=Path("streamlit_app.py").read_text()
env=dict(Path=Path,json=json,ROOT=root,RELEASE='https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v2')
exec(code[code.index('def watch_page'):code.index('try:\n    page_number =')],env)
fixture=Path('rendered/test.html')
fixture.write_text(env['watch_page'](timeline,"MSRA26-ko.mp4"))
with sync_playwright() as p:
 opts={'headless':True}
 if os.getenv('BROWSER_BIN'):
  opts.update(executable_path=os.environ['BROWSER_BIN'],args=['--single-process','--no-zygote','--disable-gpu'])
 b=p.chromium.launch(**opts)
 pg=b.new_page(viewport={'width':1280,'height':800},reduced_motion='reduce')
 errors=[]
 pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto(fixture.resolve().as_uri())
 print('video',pg.evaluate("[vMedia.readyState,vMedia.currentSrc,vMedia.duration,vMedia.canPlayType('video/mp4; codecs=\"avc1.42E01E, mp4a.40.2\"')]"),errors,flush=True)
 pg.wait_for_function("vMedia.readyState>=2",timeout=5500)
 pg.screenshot(path='rendered/cover.png')
 pg.locator('#vStart').click()
 pg.wait_for_function('!vMedia.paused && vMedia.currentTime>0.2')
 pg.locator('#vToggle').click()
 assert pg.evaluate('vMedia.paused')
 pg.locator('#vChapters').select_option('5')
 pg.wait_for_function('!vMedia.seeking && vMedia.currentTime>5')
 pg.screenshot(path='rendered/layers.png')
 pg.locator('#vSlides').click()
 assert pg.evaluate("i===5 && !document.body.classList.contains('screening')")
 pg.locator('#backDeck').click()
 pg.locator('#vChapters').select_option('8')
 pg.locator('#vSim').click()
 assert pg.evaluate("lesson.chapter===3")
 pg.locator('#backFilm').click()
 pg.locator('#vLimits').click()
 assert pg.locator('#pick').input_value()=='CARTA'
 pg.locator('#close').click()
 pg.locator('#vNext').click()
 assert pg.locator('#vChapters').input_value()=='9'
 assert pg.evaluate("""()=>{for(let n=0;n<63;n++){
  vChapters.value=''+n;vChapters.onchange();vSlides.click();
  if(i!==n)return false;
  backDeck.click();vSim.click();if(!document.body.classList.contains('lecture'))return false;
  backFilm.click();
 }return true}""")
 if len(timeline[0])>6:
  # Every spoken state, including each group of input presets, must be directly seekable.
  indexes=[i for i,r in enumerate(timeline) if r[8]==0]
  counts=pg.evaluate("""rows=>{
   let hit=[],shown=0;
   for(let n=0;n<63;n++){
    vChapters.value=''+n;vChapters.onchange();
    for (let opt of Array.from(vSteps.options)){
     const k=+opt.value;vSteps.value=String(k);vSteps.onchange()
     if(Math.abs(vMedia.currentTime-rows[k][2]-.32)>.04)throw Error('bad seek '+k);
     hit.push(k)
     if(rows[k][6]==null)continue;
     if(rows[k][7].startsWith('p')){
       vSim.click();let c=lesson.chapters[lesson.chapter],p=+rows[k][7].slice(1);
       if(c.id!==rows[k][6]||c.m.v[p].toString()!==c.v.toString())throw Error('bad input '+k);
       backFilm.click()
     }
     shown++
    }
   }
   return [hit,shown]
  }""",timeline)
  assert counts[0]==indexes and counts[1]==253,counts
  print('PASS ·',len(indexes),'visual steps and',counts[1],'trace and case links')
  pg.locator('#vChapters').select_option('8')
  pg.locator('#vSteps').select_option(index=15)
  pg.wait_for_function('!vMedia.seeking')
  pg.screenshot(path='rendered/case.png')
  for w,h in [(1366,768),(1200,680),(1024,768),(900,700),(812,375),(768,1024),(390,844),(360,740)]:
   pg.set_viewport_size({'width':w,'height':h})
   print(w,pg.evaluate("[vHead.scrollWidth-vHead.clientWidth,vFoot.scrollWidth-vFoot.clientWidth]"))
 pg.set_viewport_size({'width':390,'height':844})
 pg.screenshot(path='rendered/phone.png')
 fixture.write_text(env['watch_page'](timeline,"MSRA26-ko.mp4",6,True))
 pg.reload()
 pg.wait_for_function('vMedia.readyState>=2')
 assert pg.evaluate("i===5&&s===5&&!document.body.classList.contains('screening')")
 pg.locator('#backDeck').click()
 assert pg.locator('#vChapters').input_value()=='5'
 assert not errors, errors
 assert not pg.locator('#vProblem').is_visible()
 if len(timeline[0])>6:
  fixture.write_text(env['watch_page'](timeline,'MSRA26-ko.mp4',9,False,16))
  pg.reload()
  pg.wait_for_function('vMedia.readyState>=2 && !vMedia.seeking')
  assert pg.evaluate('vChapters.value==8 && vSteps.selectedIndex===15 && vSteps.selectedOptions[0].text.includes("Frequent lookup")')
 print('PASS · chapter links, motion, navigation and playback')
 b.close()
fixture.unlink(missing_ok=True)
