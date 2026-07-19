"""
Shared visual identity for QueryMind: "a desk lamp at night."

QueryMind runs entirely offline, on the student's own machine, over their
own notes -- a private study room, not a public web app. The palette reads
as a night study desk: deep ink background, a warm lamp-gold accent for
anything actionable, a cool ink-blue for navigation/links. One serif display
face (studious, slightly old-fashioned) is used sparingly for titles; a
plain sans carries every other bit of UI text.

Color tokens:
  --bg          #0B0F19  page background (ink)
  --surface     #131826  cards, sidebar
  --surface-2   #1B2233  elevated cards, hovers
  --border      #2A3247  hairlines
  --text        #EDEFF5  primary text
  --text-soft   #9CA5BD  secondary text
  --text-mute   #6B7488  hints, placeholders
  --accent      #E8B04B  lamp gold -- primary actions
  --accent-2    #6C8EF5  ink blue -- links, active nav, user chat bubble
  --success     #3FAE7E
  --danger      #E2685F
"""

import streamlit as st

from src.config import APP_NAME, APP_TAGLINE

BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600&display=swap');

:root {
    --bg: #0B0F19;
    --surface: #131826;
    --surface-2: #1B2233;
    --border: #2A3247;
    --text: #EDEFF5;
    --text-soft: #9CA5BD;
    --text-mute: #6B7488;
    --accent: #E8B04B;
    --accent-2: #6C8EF5;
    --success: #3FAE7E;
    --danger: #E2685F;
}

.stApp {
    background: var(--bg);
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: var(--text);
}

#MainMenu, footer, header { visibility: hidden; }

/* ---------- Sidebar: night-desk panel with page nav as a notebook spine ---------- */

section[data-testid="stSidebar"] {
    background: var(--surface);
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] * {
    color: var(--text) !important;
}

div[data-testid="stSidebarNav"] {
    padding-top: 0.5rem;
}

div[data-testid="stSidebarNav"] ul li a {
    border-radius: 10px;
    margin: 2px 8px;
    font-family: 'Inter', sans-serif;
    font-weight: 500;
    color: var(--text-soft) !important;
}

div[data-testid="stSidebarNav"] ul li a:hover {
    background: var(--surface-2);
    color: var(--text) !important;
}

div[data-testid="stSidebarNav"] ul li a[aria-selected="true"] {
    background: var(--surface-2);
    color: var(--accent) !important;
    border-left: 2px solid var(--accent);
}

/* ---------- Brand block ---------- */

.qm-brand {
    display: flex;
    align-items: baseline;
    gap: 8px;
    padding: 4px 4px 2px 4px;
}

.qm-brand-mark {
    font-family: 'Fraunces', serif;
    font-weight: 600;
    font-size: 22px;
    color: var(--accent);
}

.qm-brand-name {
    font-family: 'Fraunces', serif;
    font-weight: 600;
    font-size: 18px;
    color: var(--text);
}

.qm-brand-tagline {
    font-size: 12px;
    color: var(--text-mute);
    padding: 0 4px 14px 4px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 14px;
}

/* ---------- Page header ---------- */

.qm-page-title {
    font-family: 'Fraunces', serif;
    font-weight: 600;
    font-size: 32px;
    color: var(--text);
    margin-bottom: 2px;
}

.qm-page-subtitle {
    color: var(--text-soft);
    font-size: 15px;
    margin-bottom: 28px;
}

/* ---------- Cards ---------- */

.qm-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px 20px;
}

.qm-stat-value {
    font-family: 'Fraunces', serif;
    font-size: 28px;
    font-weight: 600;
    color: var(--text);
}

.qm-stat-label {
    font-size: 13px;
    color: var(--text-mute);
    margin-top: 2px;
}

.qm-pill {
    display: inline-block;
    font-size: 12px;
    font-weight: 500;
    padding: 3px 10px;
    border-radius: 999px;
}

.qm-pill-success { background: rgba(63,174,126,0.15); color: var(--success); }
.qm-pill-danger  { background: rgba(226,104,95,0.15); color: var(--danger); }
.qm-pill-muted   { background: var(--surface-2); color: var(--text-mute); }

/* ---------- Buttons ---------- */

.stButton > button {
    background: var(--accent);
    color: #1A1300;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 0.5rem 1rem;
}

.stButton > button:hover {
    background: #F0C168;
    color: #1A1300;
}

.stButton > button[kind="secondary"] {
    background: var(--surface-2);
    color: var(--text) !important;
    border: 1px solid var(--border);
}

/* ---------- Chat bubbles ---------- */

div[data-testid="stChatMessage"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 4px 6px;
}

/* ---------- Inputs ---------- */

.stTextInput input, .stTextArea textarea, div[data-baseweb="select"] {
    background: var(--surface) !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
}

/* ---------- Misc ---------- */

hr { border-color: var(--border); }

.qm-empty-state {
    text-align: center;
    padding: 60px 20px;
    color: var(--text-mute);
}

.qm-empty-state .qm-empty-title {
    font-family: 'Fraunces', serif;
    font-size: 20px;
    color: var(--text-soft);
    margin-bottom: 6px;
}
</style>
"""


def inject_theme(page_title: str, page_icon: str = "🕯️") -> None:
    """Call once at the top of every page: sets page config + injects CSS."""
    st.set_page_config(
        page_title=f"{APP_NAME} · {page_title}",
        page_icon=page_icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(BASE_CSS, unsafe_allow_html=True)


def render_brand() -> None:
    """Sidebar brand block, call inside `with st.sidebar:`."""
    st.markdown(
        f"""
        <div class="qm-brand">
            <span class="qm-brand-mark">◆</span>
            <span class="qm-brand-name">{APP_NAME}</span>
        </div>
        <div class="qm-brand-tagline">{APP_TAGLINE}</div>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str = "") -> None:
    st.markdown(f'<div class="qm-page-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="qm-page-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def render_stat_card(value: str, label: str) -> str:
    return f"""
    <div class="qm-card">
        <div class="qm-stat-value">{value}</div>
        <div class="qm-stat-label">{label}</div>
    </div>
    """
