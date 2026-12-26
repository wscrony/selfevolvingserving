from pathlib import Path
import base64,json
root=Path(__file__).resolve().parent
data=json.loads((root/'data.json').read_text())
raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
page=(root/'viewer.html').read_text().replace('__LAB__',(root/'labs.js').read_text()).replace('__DATA__',raw).replace('__ART__',base64.b64encode((root/'cover.png').read_bytes()).decode())
(root/'MSRA26.html').write_text(page)
print('Slides',len(data['deck']),'Main',data['main'],'States',sum(max(1,len(x['rows'])-1) for x in data['deck']))
