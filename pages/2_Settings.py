import streamlit as st

from src import db
from src.config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    DEFAULT_RETRIEVAL_K,
    EMBEDDING_MODEL,
    MAX_RETRIEVAL_K,
    MIN_RETRIEVAL_K,
    OLLAMA_MODEL,
    ensure_data_dirs,
)
from src.theme import inject_theme, render_brand, render_page_header

ensure_data_dirs()
db.init_db()

inject_theme("Settings", page_icon="⚙️")

with st.sidebar:
    render_brand()
    st.page_link("app.py", label="Back to chat", icon="💬")

render_page_header("Settings", "How QueryMind is configured, and a few knobs you can turn.")

# ---------- Retrieval tuning (session-scoped) ---------- #

st.markdown('<div class="qm-page-subtitle" style="margin-bottom:4px;">Retrieval</div>', unsafe_allow_html=True)
st.caption("How many chunks to pull from the knowledge base per question. Higher = more context, slower answers.")

if "retrieval_k" not in st.session_state:
    st.session_state.retrieval_k = DEFAULT_RETRIEVAL_K

st.session_state.retrieval_k = st.slider(
    "Chunks retrieved per question (k)",
    min_value=MIN_RETRIEVAL_K,
    max_value=MAX_RETRIEVAL_K,
    value=st.session_state.retrieval_k,
)

st.markdown("---")

# ---------- Tech stack (read-only, from config.py) ---------- #

st.markdown('<div class="qm-page-subtitle" style="margin-bottom:4px;">Tech stack</div>', unsafe_allow_html=True)

info_cols = st.columns(2)
with info_cols[0]:
    st.markdown(f"**Language model** \n`{OLLAMA_MODEL}` via Ollama, running locally")
    st.markdown(f"**Embedding model** \n`{EMBEDDING_MODEL}`")
with info_cols[1]:
    st.markdown(f"**Chunking** \n{CHUNK_SIZE} chars, {CHUNK_OVERLAP} overlap")
    st.markdown("**Vector store** \nChromaDB, persisted to disk")

st.markdown("---")

# ---------- Danger zone ---------- #

st.markdown('<div class="qm-page-subtitle" style="margin-bottom:4px;">Chat history</div>', unsafe_allow_html=True)

conversations = db.list_conversations()
st.caption(f"{len(conversations)} saved conversation(s).")

if conversations:
    to_delete = st.selectbox(
        "Delete a conversation",
        options=[c["id"] for c in conversations],
        format_func=lambda cid: next(c["title"] for c in conversations if c["id"] == cid),
    )
    if st.button("Delete selected conversation", type="secondary"):
        db.delete_conversation(to_delete)
        if st.session_state.get("conversation_id") == to_delete:
            del st.session_state["conversation_id"]
        st.success("Conversation deleted.")
        st.rerun()
