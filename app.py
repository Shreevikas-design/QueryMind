import json

import streamlit as st

from src import db
from src.config import APP_NAME, ensure_data_dirs
from src.generation import generate_answer_stream
from src.retrieval import search_documents
from src.theme import inject_theme, render_brand, render_page_header

ensure_data_dirs()
db.init_db()

inject_theme("Chat", page_icon="💬")

# ---------- Session bootstrapping ---------- #

if "conversation_id" not in st.session_state:
    conversations = db.list_conversations()
    st.session_state.conversation_id = conversations[0]["id"] if conversations else db.create_conversation()

# ---------- Sidebar: brand + conversation history ---------- #

with st.sidebar:
    render_brand()

    if st.button("＋ New chat", use_container_width=True):
        st.session_state.conversation_id = db.create_conversation()
        st.rerun()

    st.markdown(
        '<div style="font-size:12px;color:var(--text-mute);margin:18px 4px 6px;">RECENT CHATS</div>',
        unsafe_allow_html=True,
    )

    conversations = db.list_conversations()
    if not conversations:
        st.caption("No conversations yet.")
    for conv in conversations:
        is_active = conv["id"] == st.session_state.conversation_id
        label = ("● " if is_active else "") + conv["title"]
        if st.button(label, key=f"conv_{conv['id']}", use_container_width=True):
            st.session_state.conversation_id = conv["id"]
            st.rerun()

    stats = db.document_stats()
    st.markdown("---")
    st.caption(
        f"📄 {stats['indexed'] or 0} document(s) indexed · "
        f"{stats['total_chunks'] or 0} chunks"
    )
    st.page_link("pages/1_Library.py", label="Manage knowledge base", icon="📚")

    st.markdown("---")

    st.subheader("Filters")

    author_filter = st.text_input("Author")

    year_filter = st.text_input("Year")

    topic_filter = st.text_input("Topic")

# ---------- Main chat area ---------- #

render_page_header(APP_NAME, "Ask questions grounded in your own uploaded documents.")

messages = db.list_messages(st.session_state.conversation_id)

if not messages:
    stats = db.document_stats()
    if not stats["indexed"]:
        st.markdown(
            """
            <div class="qm-empty-state">
                <div class="qm-empty-title">Your knowledge base is empty</div>
                <div>Upload a PDF in the Library tab, then come back and ask a question.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="qm-empty-state">
                <div class="qm-empty-title">Ask your first question</div>
                <div>Try something like "Summarize chapter 2" or "Explain Bluetooth pairing."</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

for msg in messages:
    with st.chat_message(msg["role"], avatar="🧑‍🎓" if msg["role"] == "user" else "◆"):
        st.markdown(msg["content"])
        if msg["sources_json"]:
            sources = json.loads(msg["sources_json"])
            with st.expander(f"📖 {len(sources)} source(s)"):

                for i, src in enumerate(sources, start=1):
                    st.markdown(
                        f"**{i}. {src['source_file']}** · page {src['page']}"
                    )

                    st.caption(src["snippet"])

                    st.markdown(
                        f"**Confidence:** {src['score']}"
                    )

query = st.chat_input("Ask a question about your documents...")

if query:
    db.add_message(st.session_state.conversation_id, "user", query)

    all_conversations = db.list_conversations()
    current = next(c for c in all_conversations if c["id"] == st.session_state.conversation_id)
    if current["title"] == "New chat":
        db.rename_conversation(st.session_state.conversation_id, query[:50])

    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(query)

    with st.chat_message("assistant", avatar="◆"):
        try:
            filters = {}

            if author_filter:
                filters["author"] = author_filter

            if year_filter:
                filters["year"] = year_filter

            if topic_filter:
                filters["topic"] = topic_filter

            docs = search_documents(
                query,
                filters=filters,
                k=st.session_state.get("retrieval_k"),
            )
        except RuntimeError as exc:
            st.error(str(exc))
            st.stop()

        if not docs:
            answer = "I could not find the answer in the uploaded documents."
            st.markdown(answer)
            sources = []
        else:
            try:
                answer = st.write_stream(generate_answer_stream(query, docs))
            except RuntimeError as exc:
                st.error(str(exc))
                st.stop()

            sources = [
                {
                    "source_file": doc.metadata.get("source_file", "unknown"),
                    "page": doc.metadata.get("page", "unknown"),
                    "snippet": doc.page_content[:300],
                    "score": round(float(score), 3),
                }
                for doc, score in docs
            ]
            with st.expander(f"📖 {len(sources)} source(s)"):
                for i, src in enumerate(sources, start=1):
                    st.markdown(f"**{i}. {src['source_file']}** · page {src['page']}")
                    st.caption(src["snippet"])

                    st.markdown(
                        f"**Confidence:** {src['score']}"
                    )

    db.add_message(
        st.session_state.conversation_id,
        "assistant",
        answer,
        sources_json=json.dumps(sources) if sources else None,
    )
    db.touch_conversation(st.session_state.conversation_id)
    st.rerun()
