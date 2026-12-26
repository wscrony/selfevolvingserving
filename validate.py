"""Test the offline seminar and optionally export its final frames as a PDF.
Requires Python Playwright with Chromium. Example: python validate.py --pdf
"""
import os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
os.chdir(Path(__file__).resolve().parent)
with sync_playwright() as p:
 opts={'headless':True}
 if os.getenv('BROWSER_BIN'):
  opts.update(executable_path=os.environ['BROWSER_BIN'],args=['--single-process','--no-zygote','--disable-gpu'])
 b=p.chromium.launch(**opts)
 page=b.new_page(viewport={'width':1280,'height':720},reduced_motion="reduce")
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(Path('MSRA26.html').resolve().as_uri()+'#1-1')
 page.evaluate("document.querySelector('nav').style.display='none'")
 res=page.evaluate("""()=>{
 let ret={},tot=0,over=[];
 for (let [i,d] of D.entries()) for(let j=0;j<total(d);j++){
 draw(i,j);tot++;
 for(let el of document.querySelectorAll('td,th,.step>*,.frow>*,.line,svg text,.cover p,.cover h1')){
 let r=el.getBoundingClientRect();
 if(el.scrollWidth>el.clientWidth+2&&el.clientWidth||r.left<0||r.right>1280||r.bottom>720||el.closest('svg')&&(r.left<57||r.right>703))over.push([i+1,j+1,el.textContent]);}}
 for (let [k,m] of Object.entries(L)){
 let cases=m.v.map(v=>m.run(v)),v=m.v[0].slice();
 if(new Set(cases.map(c=>c.out)).size<2)throw Error(k+' has no decision change');
 let tests=0;
 function test(j){if(j===m.fields.length){let r=m.run(v);if(!r.out||!r.why||!r.bars.every(b=>Number.isFinite(b[1]))||r.steps.length<2)throw Error(k+JSON.stringify(v));tests++;return}
 let f=m.fields[j];for(let a of new Set([f[2],f[3],...m.v.map(z=>z[j])])){v[j]=a;test(j+1)}}
 test(0);ret[k]={cases:cases.map(x=>x.out),checks:tests}
 }
 if(!L.CARTA.run([10,4,2,0]).out.includes('457.6')||!L.CARTA.run([35,4,2,0]).out.includes('Keep the original'))throw Error('CARTA');
 if(!L.Murakkab.run([30,14,32,6]).out.includes('5 GPUs')||!L.Murakkab.run([30,26,32,6]).out.includes('6 GPUs'))throw Error('Murakkab');
 if(!L.AgentServeSim.run([80,2,2,1]).bad||L.AgentServeSim.run([80,2,2,0]).bad)throw Error('TTL');
 if(L.SymbioSys.run([39,0,0]).bad||!L.SymbioSys.run([39,5,0]).bad)throw Error('SymbioSys');
 if(!L.ShadowSched.run([0,10]).bad||L.ShadowSched.run([0,0]).bad)throw Error('ShadowSched');
 if(!L['RSI-Scale'].run([132,98,80]).bad||!L['RSI-Scale'].run([115,110,68]).bad)throw Error('RSI');
 if(!L.OasisKV.run([76]).out.includes('192')||!L.Tandem.run([600,2,300]).out.includes('B arrived first'))throw Error('Cache');
 return {slides:D.length,states:tot,over,labs:ret}}""")
 assert not res['over'],res['over']
 # The three reference maps precede every method and move both appendices.
 keys=page.evaluate('D.map(d=>d.key)')
 assert res['slides']==63 and page.evaluate('DATA.main')==48
 assert keys[5:8]==['Layer map']*3 and keys[48:52]==['Relay']*4
 assert keys[52]=='NetGenie' and keys[-1]=='EpiCoder'
 carta=keys.index('CARTA')
 relay=keys.index('Relay')
 assert carta==8 and keys.index('AgentServeSim')==20

 for name,r in res['labs'].items():
  page.evaluate('k=>openLab(k)',name)
  for idx,out in enumerate(r['cases']):
   page.locator(f'[data-case="{idx}"]').click()
   assert page.locator('#labout').inner_text()==out
  page.locator('#f0').press('Home');page.locator('#f0').press('End')
  if '--shots' in sys.argv:page.screenshot(path='lab-'+name+'.png')
  page.keyboard.press('Escape')
 page.evaluate('draw(0,0)');page.keyboard.press('ArrowRight');assert page.evaluate('i===1&&s===0')
 for key in 'olnsx':
  page.keyboard.press(key);assert page.locator('dialog').is_visible();page.keyboard.press('Escape')
 page.keyboard.press('b');assert page.evaluate('i+1===DATA.main')
 page.keyboard.press('p');assert page.evaluate('!!timer');page.keyboard.press('p')
 page.evaluate('draw(1,0)');page.keyboard.press('ArrowRight');assert page.evaluate('s')==1
 page.keyboard.press('r');assert page.evaluate('s')==0
 page.keyboard.press('o');page.fill('#filter','CARTA');page.locator(f'[data-goto="{carta}"]').click();assert page.evaluate('i')==carta
 page.locator('#exp').click();assert page.locator('#method').input_value()=='CARTA';page.keyboard.press('Escape')
 page.keyboard.press('x');page.locator('#replay').click();assert page.locator('#labout').is_hidden();page.locator('#replay').click();assert page.locator('#labout').is_visible();page.keyboard.press('Escape')
 page.evaluate("n=>go(n)",relay);page.locator('#exp').click();assert page.locator('#pick').input_value()=='Relay R14';assert '625' in page.locator('#risklist').inner_text();page.keyboard.press('Escape')
 page.evaluate("go(0)");page.keyboard.press('x');page.locator('[data-lab="Tandem"]').click();assert page.locator('#method').input_value()=='Tandem';page.keyboard.press('Escape')
 for k,ws in page.evaluate("Object.entries(DATA.risks)"):
  page.evaluate('k=>panel("limits",k)',k)
  assert page.locator('#risklist section').count()==len(ws)
  page.keyboard.press('Escape')
 assert not errors,errors
 print({k:v for k,v in res.items() if k!='labs'})
 print('presets',sum(len(v['cases']) for v in res['labs'].values()),'edge cases',sum(v['checks'] for v in res['labs'].values()))
 if '--pdf' in sys.argv:
  page.evaluate("""()=>{
  let pages=[];D.forEach((d,k)=>{draw(k,total(d)-1);let z=document.getElementById('stage').cloneNode(true);
  z.removeAttribute('id');z.querySelectorAll('button,.progress').forEach(el=>el.remove());pages.push(z)});
  document.body.replaceChildren(...pages);
  let x=document.createElement('style');x.textContent='@page{size:1280px 720px;margin:0}main{transform:none;position:relative;left:0;top:0;break-after:page}main:last-child{break-after:auto}body{overflow:visible;background:#f2efe6;-webkit-print-color-adjust:exact}*{animation:none!important}';document.head.append(x)
  }""")
  page.pdf(path='MSRA26.pdf',print_background=True,prefer_css_page_size=True)
 b.close()
