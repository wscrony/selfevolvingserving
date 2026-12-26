"""Make a short, silent demo from the HTML view. Requires Chromium and FFmpeg."""
import os, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
os.chdir(Path(__file__).resolve().parent)
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
 opts={'headless':True}
 if os.getenv('BROWSER_BIN'):
  opts.update(executable_path=os.environ['BROWSER_BIN'],args=['--single-process','--no-zygote','--disable-gpu'])
 b=p.chromium.launch(**opts)
 page=b.new_page(viewport={'width':1280,'height':800},reduced_motion="reduce")
 page.goto(Path('MSRA26.html').resolve().as_uri()+'#18-1')
 page.evaluate("document.querySelector('nav').style.display='none'")
 def capture(n):
  page.screenshot(path=str(Path(tmp)/f'{n:02}.png'),clip={'x':0,'y':40,'width':1280,'height':720})
 for n in range(3):
  capture(n)
  if n<2: page.keyboard.press('ArrowRight')
 page.locator('#exp').click()
 page.add_style_tag(content="dialog:has(#method){max-height:89vh!important}")
 for n in range(4):
  page.locator(f'[data-case="{n}"]').click()
  capture(3+n)
 b.close()
 subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','1/3','-i',tmp+'/%02d.png','-vf','scale=960:-1:flags=lanczos,split[x][z];[x]palettegen=stats_mode=diff[p];[z][p]paletteuse=dither=none','-loop','0','preview.gif'],check=True)
