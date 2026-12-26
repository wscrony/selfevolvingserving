"""Launch the bundled presentation with streamlit run streamlit_app.py."""
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="MSRA 26 · Agentic AI Serving · English walkthrough", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown("""
<style>
header[data-testid="stHeader"],footer {display:none}
.stMainBlockContainer, .block-container {padding:0!important;max-width:none!important}
[data-testid="stVerticalBlock"] {gap:0}
iframe[title="streamlit.components.v1.html"], [data-testid="stIFrame"] iframe,
iframe[srcdoc] {height:100vh!important;height:100dvh!important;display:block}
</style>""", unsafe_allow_html=True)
components.html(Path(__file__).with_name("MSRA26.html").read_text(encoding="utf-8"),
                height=760, scrolling=False)
