"""Serve the chaptered Full walkthrough, the interactive slides and the simulators."""
import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="MSRA 26 · Agentic AI Serving · Full walkthrough", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown("""
<style>
header[data-testid="stHeader"],footer {display:none}
.stMainBlockContainer, .block-container {padding:0!important;max-width:none!important}
[data-testid="stVerticalBlock"] {gap:0}
iframe[title="streamlit.components.v1.html"], [data-testid="stIFrame"] iframe,
iframe[srcdoc] {height:100vh!important;height:100dvh!important;display:block}
</style>""", unsafe_allow_html=True)
ROOT = Path(__file__).resolve().parent
# Switch only after a verified timeline is committed alongside its chapter list.
EDITION = next(v for v in ("v7", "v6", "v5", "v4")
               if (ROOT / "cinema" / f"{v}-timeline.json").is_file())
RELEASE = "https://github.com/wscrony/selfevolvingserving/releases/download/msra26-ko-" + EDITION
MP4 = RELEASE + "/MSRA26-ko.mp4"

def playback_data():
    # The browser issues range requests to the public release. In particular,
    # do not pin an entire HD movie per edition in the Streamlit process.
    timeline=json.loads((ROOT / f"cinema/{EDITION}-timeline.json").read_text(encoding="utf-8"))
    return timeline, MP4

def watch_page(timeline, source, slide=1, show_slide=False, walk_step=0,
               loop=None, phase=None, cite=None, animated=False,comparison=None,lab=False,preset=None,study=False,tab="rsi"):
    def embed(value):
        return json.dumps(value, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")

    seminar = (ROOT / "MSRA26.html").read_text(encoding="utf-8")
    cinema = ROOT / "cinema"
    player = (cinema / "watch.html").read_text(encoding="utf-8")
    papers = json.loads((cinema / "papers.json").read_text(encoding="utf-8"))
    target = dict(loop=loop, phase=phase, cite=cite, animated=animated, comparison=comparison, lab=lab,preset=preset,study=study,tab=tab)
    player = (player.replace("__TIMECODES__", embed(timeline)).replace("__MEDIA__", embed(source))
              .replace("__PAPERS__", embed(papers)).replace("__START_TARGET__", embed(target))
              .replace("__RELEASE__", RELEASE))
    player = player.replace("__WALK_STEP__", str(walk_step))
    player = player.replace("__SLIDE_NO__", str(slide)).replace("__SLIDE_VIEW__", json.dumps(show_slide))
    if (cinema / "interactive.html").exists():
        from cinema.edition import panels
        interactive = (cinema / "interactive.html").read_text(encoding="utf-8")
        player += (interactive.replace("__PANELS__", embed(panels))
                   .replace("__PIPE_JS__", (cinema / "pipe.js").read_text(encoding="utf-8"))
                   .replace("__PIPE_CSS__", (cinema / "pipe.css").read_text(encoding="utf-8")))
    player += (cinema / "compare-lab.html").read_text(encoding="utf-8")
    from field.dataset import load_study
    study = (ROOT / "field/explorer.html").read_text(encoding="utf-8")
    checks = ROOT / "field/slo"
    for marker, script in (("__SLO_VIEW__", "view.js"), ("__SLO_GPU__", "gpu_view.js")):
        study = study.replace(marker, (checks / script).read_text(encoding="utf-8"))
    payload = load_study()
    player += study.replace("__STUDY__", embed(payload))
    if EDITION != "v7":
        player=player.replace("scope:'field-scope',live:'field-live'", "scope:'field-capacity',live:'field-gpucheck'")
    if EDITION not in ("v6","v7"):
        player += "<style>#cinema #vSLOFilm,#fsLab .fsHead #fsWatch{display:none}</style>"
    if not any(len(r)==13 and r[11]==-4 for r in timeline):
        player += "<style>#cinema #vHead #vStudyFilm,#fsLab #fsWatch,#fsLab [data-film],#vCaseBar [href*='Trace-study']{display:none}</style>"
    return seminar.replace("</body></html>", player + "</body></html>")

def integer_param(name):
    try:
        return int(st.query_params.get(name, ""))
    except ValueError:
        return None

try:
    page_number = min(63, max(1, int(st.query_params.get("slide","1"))))
except ValueError:
    page_number = 1
try:
    walk_step = max(0, int(st.query_params.get("step","0")))
except ValueError:
    walk_step = 0
components.html(watch_page(*playback_data(), slide=page_number, walk_step=walk_step,
                           loop=integer_param("loop"), phase=integer_param("phase"),
                           cite=integer_param("cite"), animated=st.query_params.get("view")=="animated",
                           comparison=st.query_params.get("compare"), preset=st.query_params.get("preset"), lab=st.query_params.get("view")=="compare",
                           study=st.query_params.get("view")=="study", tab=st.query_params.get("tab","rsi"),
                           show_slide=st.query_params.get("view")=="slides"),
                height=760, scrolling=False)
