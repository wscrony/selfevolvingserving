"""Exercise every chapter address and the links between video, slides and calculator."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os,sys
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root))
output=Path(os.getenv("VIDEO_FIXTURE_DIR","rendered"))
timeline=json.loads((output/"timeline.json").read_text())
code=Path("streamlit_app.py").read_text()
env=dict(Path=Path,json=json,ROOT=root,RELEASE='https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v4')
exec(code[code.index('def watch_page'):code.index('try:\n    page_number =')],env)
fixture=output/'test.html'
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
 pg.screenshot(path=output/'cover.png')
 pg.locator('#vStart').click()
 pg.wait_for_function('!vMedia.paused && vMedia.currentTime>0.2')
 pg.locator('#vToggle').click()
 assert pg.evaluate('vMedia.paused')
 pg.locator('#vChapters').select_option('5')
 pg.wait_for_function('!vMedia.seeking && vMedia.currentTime>5')
 pg.screenshot(path=output/'layers.png')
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
     if(Math.abs(vMedia.currentTime-rows[k][2]-(rows[k].length===13?2.18:rows[k].length>=12 && rows[k][7]!=='cite'?.84:.32))>.04)throw Error('bad seek '+k);
     hit.push(k)
     if(rows[k][6]==null||rows[k].length>=12)continue;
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
  pg.screenshot(path=output/'case.png')
  if any(len(row)==12 for row in timeline):
   expected={}
   for n,row in enumerate(timeline):
    if len(row)==12:
     expected.setdefault((row[6],row[11]),n)
   pg.locator('#vLoops').click()
   assert pg.locator('#vMethodList [data-phase]').count()==36
   assert pg.locator('#vMethodList a').count()==4
   pg.screenshot(path=output/'policy.png')
   for method in [2,4,7,8]:
    for phase in range(9):
     idx=expected[method,phase]
     button=pg.locator(f'#vMethodList [data-method="{method}"][data-phase="{phase}"]')
     assert int(button.get_attribute('data-cue'))==idx
     button.click()
     assert not pg.locator('#vIndex').is_visible()
     assert abs(pg.evaluate('vMedia.currentTime')-timeline[idx][2]-.84)<.04
     assert int(pg.locator('#vSteps').input_value())==idx
     pg.locator('#vLoops').click()
   pg.locator('#vSources').click()
   assert pg.locator('#vSourceList a').count()==pg.locator('#vSourceList [data-cite]').count()==25
   for method,phase in expected:
    if phase==-2:
     button=pg.locator(f'#vSourceList [data-cite="{method}"]')
     assert int(button.get_attribute('data-cue'))==expected[method,-2]
   pg.locator('#vSourceList [data-cite="26"]').click()
   assert int(pg.locator('#vSteps').input_value())==expected[26,-2]
   print('PASS · 36 phase jumps and 25 citation targets')
  for w,h in [(1366,768),(1200,680),(1024,768),(900,700),(812,375),(768,1024),(390,844),(360,740)]:
   pg.set_viewport_size({'width':w,'height':h})
   pg.locator('#vLoops').click()
   overflow=pg.evaluate("[vHead,vFoot,vIndex].map(x=>x.scrollWidth-x.clientWidth)")
   print(w,overflow)
   assert max(overflow)<=2,(w,overflow)
   if w==390:pg.screenshot(path=output/'policy-phone.png')
   pg.locator('#vIndexClose').click()
 pg.set_viewport_size({'width':390,'height':844})
 pg.screenshot(path=output/'phone.png')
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
  assert pg.evaluate('vChapters.value==8 && vSteps.selectedOptions[0].text.includes("Frequent lookup")')
  if any(len(row)==12 for row in timeline):
   for params,key in [({'loop':2},(2,-2)),({'loop':4,'phase':0},(4,0)),({'loop':7,'phase':8},(7,8)),({'loop':8,'phase':6},(8,6)),({'cite':27},(27,-2))]:
    fixture.write_text(env['watch_page'](timeline,'MSRA26-ko.mp4',**params))
    pg.reload()
    pg.wait_for_function('vMedia.readyState>=2 && !vMedia.seeking')
    assert int(pg.locator('#vSteps').input_value())==expected[key],params
   print('PASS · direct loop, phase, citation and legacy slide links')
   if any(len(row)==13 for row in timeline):
    pg.set_viewport_size({'width':1280,'height':800})
    for key in ('overview','symbio','agent','shadow','rsi','limit'):
     if key=='overview':
      pg.locator('#vCompareFilm').click()
     else:
      pg.locator('#vLoops').click()
      pg.locator('[data-case="'+key+'"]').click()
     pg.wait_for_function('!vMedia.paused && !vMedia.seeking')
     ts=next(r[2] for r in timeline if len(r)==13 and r[12]==key)
     assert abs(pg.evaluate('vMedia.currentTime')-ts)<1.5,key
     pg.locator('#vCompare').click()
     assert pg.locator('#raceLab').is_visible()
     assert pg.locator('#rcTabs button[aria-pressed=true]').get_attribute('data-rview')==key
     pg.locator('#rcClose').click()
    fixture.write_text(env['watch_page'](timeline,'MSRA26-ko.mp4',lab=True,comparison='rsi'))
    pg.reload()
    pg.wait_for_function('raceLab.open && vMedia.readyState>=2 && !vMedia.seeking')
    pg.screenshot(path=output/'lab.png')
    for preset,answers in [('20,140,0',(2,2)),('30,140,0',(2,2)),('31,140,0',(1,2)),('190,140,0',(1,2)),('190,140,20',(1,2)),('190,140,21',(1,1))]:
     pg.locator('[data-rc="'+preset+'"]').click()
     assert pg.locator('#rcResults tr td:nth-child(4)').all_text_contents()==[f'{n}/2' for n in answers]
    for w,h in [(1440,800),(1180,650),(1024,768),(768,1024),(390,844),(360,720)]:
     pg.set_viewport_size({'width':w,'height':h})
     assert pg.evaluate('raceLab.scrollWidth<=raceLab.clientWidth+1')
     if w==390:pg.screenshot(path=output/'case-lab-phone.png')
    pg.set_viewport_size({'width':1280,'height':760})
    pg.locator('#rcReset').click()
    pg.locator('[data-rview="rsi"]').click()
    pg.locator('#rcWatch').click()
    pg.wait_for_function('!vMedia.paused && !vMedia.seeking && !raceLab.open')
    assert abs(pg.evaluate('vMedia.currentTime')-next(r[2] for r in timeline if len(r)==13 and r[12]=='rsi'))<1.5
    print('PASS · six comparison chapters, six presets, direct lab and video return')
   if (root/'cinema/interactive.html').exists():
    fixture.write_text(env['watch_page'](timeline,'MSRA26-ko.mp4',loop=7,phase=6,animated=True))
    pg.reload()
    pg.wait_for_function('pScreen.open && vMedia.readyState>=2 && !vMedia.seeking')
    pg.set_viewport_size({'width':1280,'height':760})
    assert pg.locator('#pMethod').input_value()=='7'
    assert pg.locator('#pPhase').input_value()=='6'
    for method in [2,4,7,8]:
     pg.locator('#pMethod').select_option(str(method))
     assert pg.locator('#pipeline .pBook').is_visible()
     for phase in range(9):
      pg.locator('#pPhase').select_option(str(phase))
      assert pg.locator('#pipeline .active').text_content().startswith(str(phase+1)+' ')
      assert pg.locator('#pCaption').text_content()==timeline[expected[method,phase]][4]
    pg.locator('#pPhase').select_option('6')
    pg.locator('#pNext').click()
    pg.screenshot(path=output/'policy-state.png')
    pg.locator('#pVideo').click()
    pg.wait_for_function('!pScreen.open && !vMedia.paused && !vMedia.seeking')
    assert abs(pg.evaluate('vMedia.currentTime')-timeline[expected[8,6]+1][2])<1
    pg.locator('#vAnimation').click()
    assert pg.locator('#pScreen').is_visible()
    pg.locator('#pClose').click()
    print('PASS · 36 independent animations and narrated return')
 assert not errors,errors
 print('PASS · chapter links, motion, navigation and playback')
 b.close()
fixture.unlink(missing_ok=True)
