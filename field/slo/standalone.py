"""Create a portable HTML copy of the public interactive study for the release.
All plots and recorded timing controls run offline. The film needs a connection.
"""
from pathlib import Path
import json, os, sys, types
root=Path(__file__).resolve().parents[2]
os.chdir(root)
sys.path.insert(0,str(root))
# Import only the renderer. The wrapper below supplies its two presentation hooks.
st=types.ModuleType('streamlit')
c=types.ModuleType('streamlit.components')
v=types.ModuleType('streamlit.components.v1')
for x in (st,c,v):sys.modules[x.__name__]=x
st.components=c
c.v1=v
v.html=st.markdown=st.set_page_config=lambda *args,**opts: None
st.query_params={}
import streamlit_app as ui
ui.EDITION='v7'
ui.RELEASE='https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-v7'
timeline=json.loads((root/'release7/timeline.json').read_text())
html=ui.watch_page(timeline,ui.RELEASE+'/MSRA26-ko.mp4',study=True,tab='scope')
for marker in ['__TIMECODES__','__MEDIA__','__STUDY__','__SLO_VIEW__','__SLO_GPU__']:
    assert marker not in html
for known in ['Does the result hold across the full workload?', 'glPlaySingle', 'field-live','field-scope','/msra26-ko-v7/MSRA26-ko.mp4']:
    assert known in html
(root/'release7/SLO-experiments.html').write_text(html)
