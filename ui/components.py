import html, re
from pathlib import Path
import streamlit as st

def load_css():
    st.markdown(f"<style>{(Path(__file__).parent / 'styles.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

def card_html(label, value, icon, foot, accent, delta=None, tone="neutral"):
    extra = f"<div class='delta {tone}'>{delta}</div>" if delta else ""
    return (f"<div class='card'><div class='top'><span>{label}</span><span style='color:{accent}'>{icon}</span></div>"
            f"<div class='val'>{value}</div>{extra}<small>{foot}</small></div>")

def sql_blocks(path):
    """Split answers.sql on its '-- Qn.' headings."""
    if not path.exists():
        return {}
    parts = re.split(r"(?m)^(?=-- Q\d+\.)", path.read_text(encoding="utf-8"))
    return {int(m[1]): p.strip() for p in parts if (m := re.match(r"-- Q(\d+)\.", p))}

def highlight(text):
    return re.sub(r"(?<![\w#=.])(₹?-?\d[\d,:]*(?:\.\d+)?(?:e-?\d+)?%?)", r"<strong>\1</strong>", html.escape(text))
