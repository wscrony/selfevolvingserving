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
 page.goto(Path('MSRA26.html').resolve().as_uri())
 for n,(c,j,i) in enumerate([(0,0,0),(0,1,0),(0,3,0),(0,4,1),(0,5,1),(0,6,1),(0,8,1),(4,7,0),(4,7,1),(4,9,1),(4,12,1)]):
  page.evaluate('([c,j])=>lesson.jump(c,j)',[c,j])
  if j and j!=8 and j!=12: page.locator(f'[data-preset="{i}"]').click()
  page.screenshot(path=str(Path(tmp)/f'{n:02}.png'),clip={'x':0,'y':40,'width':1280,'height':720})
 b.close()
 subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','1/3','-i',tmp+'/%02d.png','-vf','scale=960:-1:flags=lanczos,split[x][z];[x]palettegen=stats_mode=diff[p];[z][p]paletteuse=dither=none','-loop','0','preview.gif'],check=True)
