"""Exercise the English lecture and slides. --export writes timed captions and a transcript."""
import json
import os
from pathlib import Path
import re
import sys
from playwright.sync_api import sync_playwright

os.chdir(Path(__file__).resolve().parent)


def check_english(content):
    assert not re.search(r'[\uac00-\ud7af]', content), 'A caption or source still contains Korean text'


with sync_playwright() as p:
    opts = {'headless': True}
    if os.getenv('BROWSER_BIN'):
        opts.update(executable_path=os.environ['BROWSER_BIN'],
                    args=['--single-process', '--no-zygote', '--disable-gpu'])
    b = p.chromium.launch(**opts)
    pg = b.new_page(viewport={'width': 1280, 'height': 720}, reduced_motion="reduce")
    pg.set_default_timeout(6000)
    errors = []
    pg.on("pageerror", lambda err: errors.append(str(err)))
    pg.goto(Path("MSRA26.html").resolve().as_uri())
    assert pg.locator("#film").is_visible(), errors
    print(pg.evaluate("lesson.chapters.map(c=>[c.key,c.scenes.length,Math.round(c.end-c.begin)])"))
    assert pg.evaluate("""() => {
      const cs=lesson.chapters;
      return D.length===63 && DATA.main===48 && lesson.mainLength===16 && cs.length===28
        && cs[0].key===OVER && cs[0].scenes[9].kind==='map' && cs[0].scenes[10].kind==='map'
        && cs[4].slide===21 && cs[16].slide===49 && cs[27].slide===63
        && cs.slice(1,15).every(c=>D[c.slide-1].key===c.key)
        && cs.slice(16).every(c=>D[c.slide-1].key===c.key)
        && D.slice(5,8).every(s=>s.key==='Layer map');
    }""")
    if '--export' in sys.argv:
        for stem, region in [('lecture', '0,lesson.mainLength'), ('appendix', 'lesson.mainLength')]:
            srt = pg.evaluate('lesson.subtitles(lesson.chapters.slice('+region+'))')
            check_english(srt)
            assert srt.startswith('1\n00:00:00,000 --> ')
            Path(stem + '.en.srt').write_text(srt, encoding='utf-8-sig')
        md = pg.evaluate(r"""()=>{
          const out=['# Agentic AI serving',
            'This transcript follows the default examples at normal speed. Changing an input updates the on-screen calculations, captions and timing. The optional appendix starts on its own clock.'];
          const stamp=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0');
          function table(rows){
            const cell=x=>String(x).replaceAll('|','\\|').replaceAll('\n',' ');
            const render=r=>'| '+r.map(cell).join(' | ')+' |';
            if(rows.length<2 || rows.some(r=>r.length!==rows[0].length))throw Error('Invalid layer map');
            return [render(rows[0]),render(rows[0].map(()=>'---')),...rows.slice(1).map(render)].join('\n');
          }
          for(const c of lesson.chapters){
            if(c.id===lesson.mainLength)out.push('# Optional appendix');
            out.push('## '+stamp(c.begin)+' · '+c.key+' · '+c.title);
            if(c.m)out.push(c.m.ref);
            const links=new Set();
            for(const d of D)if(d.key===c.key)for(const k of d.refs)links.add(k);
            for(const z of c.scenes){
              out.push('### '+stamp(z.start)+' · '+z.name);
              const tag=evidenceTag(c,z);
              if(!tag || typeof tag!=='string')throw Error('Missing evidence tag for '+c.key+' / '+z.name);
              out.push('**'+tag+'**');
              if(z.kind==='map'){
                out.push(table(STACK[z.n-9].rows));
                for(const k of D[5+z.n-9].refs) links.add(k);
              }else{
                out.push(z.vars.map(([a,b])=>'- **'+a+'** · '+b).join('\n'));
              }
              out.push(z.script);
            }
            const refs=[...links].filter(k=>DATA.refs[k]?.[1]).map(k=>'['+k+']('+DATA.refs[k][1]+')');
            out.push('See slide '+c.slide+' in the evidence deck.'+(refs.length?'  '+refs.join(' · '):''));
          }
          return out.join('\n\n')
        }""")
        check_english(md)
        assert md.count('### ') == pg.evaluate("lesson.chapters.reduce((a,c)=>a+c.scenes.length,0)")
        Path('transcript.md').write_text(md+'\n', encoding='utf-8')
    results = pg.evaluate(r"""()=>{
      let count=0,cases=0,issues=[];
      const check=(n,j)=>{
        const c=lesson.chapters[n],z=c.scenes[j];
        lesson.jump(n,j);
        const id=c.key+' / '+j;
        if(!z||z.start>=z.end||!z.script||(z.kind!=='map'&&z.vars.length<2)
           ||!$('ccband').innerText.includes(z.script.slice(0,6)))throw Error(id+' caption');
        if(/NaN|undefined|Infinity|[\uac00-\ud7af]/.test($('story').innerText+$('ccband').innerText))
          throw Error(id+' invalid value or untranslated text');
        const checkBox=(el,box)=>{
          if(!box||!el.getClientRects().length)return;
          const x=el.getBoundingClientRect(),p=box.getBoundingClientRect();
          if(x.left<p.left-4||x.right>p.right+5||x.bottom>p.bottom+4||x.top<p.top-4)
            issues.push([n,j,el.tagName,el.textContent.slice(0,28),Math.round(x.right-p.right),Math.round(x.bottom-p.bottom)]);
        };
        for(const e of document.querySelectorAll('#story button,#ledger .item b,#newstate h3,#story svg text,#story h2 span,#trail em,#story table'))
          checkBox(e,$('story'));
        for(const e of document.querySelectorAll('#ledger .item b,#trail em,#ccband p,#motion svg text'))
          checkBox(e,e.closest('.item,#trail,#ccband,#motion'));
        const txt=[...document.querySelectorAll('#story svg text')].map(e=>[e.textContent,e.getBoundingClientRect()]);
        for(const [u,[label,x]] of txt.entries())for(const [l,y] of txt.slice(u+1))
          if(Math.min(x.right,y.right)-Math.max(x.left,y.left)>3&&Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top)>4)
            issues.push([n,j,label,l]);
        count++;
      };
      for(let n=0;n<lesson.chapters.length;n++){
        const c=lesson.chapters[n],m=c.m;
        for(let j=0;j<c.scenes.length;j++)check(n,j);
        if(!m)continue;
        for(const v of [...m.v,m.fields.map(f=>f[2]),m.fields.map(f=>f[3])]){
          lesson.changeInputs(v,-1,0);cases++;
          for(let j=0;j<lesson.chapters[n].scenes.length;j++)check(n,j);
        }
        lesson.changeInputs(m.v[0],0,0);
      }
      lesson.jump(0);return {count,cases,issues:[...new Set(issues.map(e=>JSON.stringify(e)))]};
    }""")
    print(json.dumps(results,ensure_ascii=False)[:2100])

    def close_dialog():
        pg.keyboard.press('Escape')
        pg.locator('dialog').wait_for(state='hidden')

    # An overview tab should leave the lecture position intact.
    pg.locator('[data-cmd="map"]').first.click()
    dialog = pg.locator('dialog')
    assert dialog.is_visible()
    dialog.locator('[data-map="1"]').click()
    check_english(dialog.inner_text())
    assert 'OasisKV' in dialog.inner_text()
    dialog.locator('[data-map="0"]').click()
    assert 'CARTA' in dialog.inner_text()
    close_dialog()
    assert pg.evaluate('lesson.chapter===0&&lesson.step===0')

    pg.locator('#moviePlay').click()
    pg.wait_for_function('lesson.time>0.18')
    pg.locator('#moviePlay').click()
    assert not pg.evaluate('lesson.playing')
    pg.locator('#rate').select_option('3')
    pg.locator('[data-step="4"]').click()
    pg.locator('[data-preset="1"]').click()
    assert 'Evicted' in pg.locator('#ledger').inner_text()
    pg.locator('[data-cmd="compare"]').click()
    pg.locator('[data-result="1"]').click()
    assert '7.3 s' in pg.locator('#ledger').inner_text()
    # Both the on-screen button and the X shortcut must recalculate the active run.
    pg.locator('[data-cmd="params"]').click()
    check_english(dialog.inner_text())
    pg.locator('[data-range="2"]').press('Home')
    assert 'on time' in pg.locator('#trialOut').inner_text()
    pg.locator('#seeResult').click()
    assert 'met' in pg.locator('#ledger').inner_text()
    pg.keyboard.press('x')
    assert dialog.is_visible()
    pg.locator('[data-range="2"]').press('End')
    assert 'late' in pg.locator('#trialOut').inner_text()
    pg.locator('#seeResult').click()
    assert '7.3 s' in pg.locator('#ledger').inner_text()

    pg.locator('[data-section="2"]').click()
    pg.locator('[data-chapter="4"]').click()
    # A new context step precedes each of the fourteen method traces.
    pg.locator('[data-step="8"]').click()
    pg.locator('[data-preset="1"]').click()
    assert 'Evict A' in pg.locator('#ledger').inner_text()
    pg.keyboard.press('x')
    pg.locator('[data-range="3"]').press('Home')
    pg.locator('#seeInput').click()
    assert 'No eviction' in pg.locator('#ledger').inner_text()
    pg.locator('[data-cmd="script"]').click()
    pg.locator('.cue[data-step="6"]').click()
    assert pg.evaluate('lesson.step===6')
    pg.locator('#srcBtn').click()
    assert pg.evaluate("i===20&&!document.body.classList.contains('lecture')")
    pg.keyboard.press('x')
    assert pg.locator('#method').input_value()=='AgentServeSim'
    check_english(dialog.inner_text())
    pg.locator('[data-case="1"]').click()
    before=pg.locator('#labout').inner_text()
    pg.locator('#f3').press('Home')
    assert pg.locator('#labout').inner_text()!=before
    close_dialog()
    pg.locator('#watch').click()
    assert pg.evaluate('lesson.chapter===4')
    pg.keyboard.press('l')
    assert pg.locator('#pick').input_value()=='AgentServeSim'
    close_dialog()
    pg.evaluate('lesson.seek(lesson.chapters[5].begin-.1)')
    pg.keyboard.press('Space')
    assert pg.evaluate('lesson.playing'),pg.evaluate('[document.activeElement.id,lesson.time,document.hidden,document.querySelector("dialog").open]')
    pg.wait_for_function("lesson.chapter===5 && lesson.step===0",timeout=4000)
    pg.keyboard.press('Space')
    pg.evaluate('lesson.seek(lesson.total-.1);lesson.toggle()')
    pg.wait_for_function('!lesson.playing')
    assert pg.evaluate('lesson.chapter===15')
    pg.locator('[data-section="6"]').click()
    pg.locator('[data-chapter="16"]').click()
    assert pg.evaluate('lesson.chapter===16')
    pg.set_viewport_size({'width':390,'height':844})
    pg.evaluate('lesson.jump(4,8)')
    assert pg.locator('#ccband').is_visible()
    assert pg.evaluate("document.querySelector('#film').scrollWidth<=391")
    assert not errors,errors
    assert not results['issues'],results['issues'][:5]
    print('PASS · English player, layer maps, sliders, transcript, branches, sources, chapter transitions and mobile width')
    b.close()
