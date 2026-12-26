from pathlib import Path
from edition import panels
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
 opts={'headless':True}
 if os.environ.get('BROWSER_BIN'):opts.update(executable_path=os.environ['BROWSER_BIN'],args=['--disable-gpu','--single-process','--no-zygote'])
 b=p.chromium.launch(**opts)
 pg=b.new_page(viewport={'width':1280,'height':720})
 pg.goto(Path('MSRA26.html').resolve().as_uri()+'#1-1')
 pg.add_style_tag(path='cinema/pipe.css')
 pg.evaluate('p=>window.policyPanels=p',panels)
 pg.add_script_tag(path='cinema/pipe.js')
 fails=[]
 for key,panel in panels.items():
  id,scene=key.split(':')
  z=pg.evaluate("""([id,scene,h])=>{
   let st=flowFrame(+id,scene,h);
   let bad=[...document.querySelectorAll('#pipeline .pRow span,#pipeline .pRow strong,#pipeline .pHead,#pipeline .pName,#pipeline .pFoot,#pipeline .pQuestion')].filter(q=>q.scrollWidth>q.clientWidth+2||q.getBoundingClientRect().right>1270).map(q=>q.textContent);
   let q=document.querySelector('#pipeline .pQuestion');
   if(q&&q.getBoundingClientRect().top<document.querySelector('#pipeline .pBy').getBoundingClientRect().bottom)bad.push('citation overlap');
   if(st.bottom>595)bad.push(st.bottom);
   for(let el of document.querySelectorAll('#pipeline svg g'))if(el.querySelector('text').getComputedTextLength()>el.querySelector('rect').getBBox().width-1)bad.push('node '+el.textContent);
   return bad
  }""",[id,scene,len(panel['say'])-1])
  if z:fails.append((key,z))
  if key in ['2:loop12','7:loop5','4:loop9','3:cite','8:loop12','7:loop7','2:loop5']:
   pg.screenshot(path='rendered/qa-'+id+'-'+scene+'.png')
 print('Panel check',len(panels),fails,flush=True)
 assert not fails
 b.close()
