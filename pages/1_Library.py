import os
import fitz
import streamlit as st

from src import db
from src.config import DOCUMENT_FOLDER, ensure_data_dirs
from src.ingestion import ingest_files
from src.theme import inject_theme, render_brand, render_page_header, render_stat_card

ensure_data_dirs()
db.init_db()

inject_theme("Library", page_icon="📚")

with st.sidebar:
    render_brand()
    st.page_link("app.py", label="Back to chat", icon="💬")

render_page_header("Library", "Upload the PDFs QueryMind should learn from.")

# ---------- Stats row ---------- #

stats = db.document_stats()
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(render_stat_card(str(stats["total"] or 0), "Documents uploaded"), unsafe_allow_html=True)
with c2:
    st.markdown(render_stat_card(str(stats["indexed"] or 0), "Indexed & searchable"), unsafe_allow_html=True)
with c3:
    st.markdown(render_stat_card(str(stats["total_chunks"] or 0), "Chunks in knowledge base"), unsafe_allow_html=True)

st.write("")

# ---------- Upload ---------- #

uploaded_files = st.file_uploader(
    "Upload PDF files",
    type=["pdf"],
    accept_multiple_files=True,
    help="Re-uploading a file you've already indexed is safe — it will be skipped, not re-embedded.",
)

if uploaded_files:
    new_filenames = []
    for file in uploaded_files:
        save_path = os.path.join(DOCUMENT_FOLDER, file.name)
        if not os.path.exists(save_path):
            with open(save_path, "wb") as f:
                f.write(file.getbuffer())
        new_filenames.append(file.name)

    with st.spinner("Indexing new documents..."):
        summary = ingest_files(DOCUMENT_FOLDER, new_filenames)

    if summary["added"]:
        st.success(f"Indexed {len(summary['added'])} document(s): {', '.join(summary['added'])}")
    if summary["skipped"]:
        st.info(f"Skipped {len(summary['skipped'])} already-indexed document(s): {', '.join(summary['skipped'])}")
    if summary["failed"]:
        for filename, error in summary["failed"]:
            st.error(f"Failed to index **{filename}**: {error}")

st.markdown("---")

# ---------- Document table ---------- #

st.markdown('<div class="qm-page-subtitle" style="margin-bottom:12px;">Knowledge base</div>', unsafe_allow_html=True)

documents = db.list_documents()

if not documents:
    st.markdown(
        """
        <div class="qm-empty-state">
            <div class="qm-empty-title">No documents yet</div>
            <div>Upload a PDF above to start building your knowledge base.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    status_pill = {
        "indexed": '<span class="qm-pill qm-pill-success">Indexed</span>',
        "failed": '<span class="qm-pill qm-pill-danger">Failed</span>',
        "pending": '<span class="qm-pill qm-pill-muted">Pending</span>',
    }

    for doc in documents:

        with st.container():

            cols = st.columns([2, 4, 2, 2, 2])

            pdf_path = os.path.join(
                DOCUMENT_FOLDER,
                doc["filename"]
            )

            if os.path.exists(pdf_path):

                try:

                    pdf = fitz.open(pdf_path)

                    page = pdf[0]

                    pix = page.get_pixmap()

                    preview_path = pdf_path + ".png"

                    pix.save(preview_path)

                    cols[0].image(
                        preview_path,
                        width=100
                    )

                except Exception:

                    cols[0].caption(
                        "No preview"
                    )

            cols[1].markdown(
                f"**📄 {doc['filename']}**"
            )

            cols[2].markdown(
                status_pill.get(
                    doc["status"],
                    ""
                ),
                unsafe_allow_html=True,
            )

            cols[3].caption(
                f"{doc['num_pages']} pages · {doc['num_chunks']} chunks"
            )

            cols[4].caption(
                doc["uploaded_at"][:16].replace(
                    "T",
                    " "
                )
            )

            if doc["status"] == "failed" and doc["error_message"]:
                st.caption(
                    f"⚠️ {doc['error_message']}"
                )

            st.markdown(
                '<hr style="margin:6px 0;">',
                unsafe_allow_html=True,
            )
