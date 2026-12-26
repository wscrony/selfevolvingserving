"""Exercise every chapter address and the links between video, slides and calculator."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os
root=Path(__file__).resolve().parents[1]
os.chdir(root)
timeline=json.loads(Path("rendered/timeline.json").read_text())
code=Path("streamlit_app.py").read_text()
env=dict(Path=Path,json=json,ROOT=root,RELEASE='https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v1')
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
 print('PASS · chapter links, motion, navigation and playback')
 b.close()
fixture.unlink(missing_ok=True)
