import os
import streamlit as st

from src.ingestion import load_documents
from src.retrieval import create_vector_store, search_documents
from src.generation import generate_answer

DOCUMENT_FOLDER = "data/documents"

os.makedirs(DOCUMENT_FOLDER, exist_ok=True)

st.set_page_config(
    page_title="QueryMind",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- CSS ---------- #

st.markdown(
    """
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #020617 0%,
        #0f172a 50%,
        #111827 100%
    );
}

/* Hide streamlit footer */

footer {
    visibility: hidden;
}

header {
    visibility: hidden;
}

/* Main title */

.main-title {
    text-align: center;
    font-size: 65px;
    font-weight: 800;
    color: white;
    margin-bottom: 0px;
}

.subtitle {
    text-align: center;
    color: #94a3b8;
    font-size: 22px;
    margin-bottom: 35px;
}

/* Stats cards */

.metric-card {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 18px;
    padding: 20px;
    text-align: center;
}

/* AI response */

.answer-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 18px;
    padding: 25px;
    color: white;
    line-height: 1.8;
    font-size: 18px;
}

/* Search button */

.stButton > button {
    width: 100%;
    height: 55px;
    border-radius: 14px;
    border: none;
    font-size: 18px;
    font-weight: bold;
    background: linear-gradient(
        90deg,
        #2563eb,
        #7c3aed
    );
    color: white;
}

</style>
""",
    unsafe_allow_html=True
)

# ---------- TITLE ---------- #

st.markdown(
    """
<h1 class="main-title">
🧠 QueryMind
</h1>

<p class="subtitle">
Upload documents, build a knowledge base and chat with your data in real time.
</p>
""",
    unsafe_allow_html=True
)

# ---------- SIDEBAR ---------- #

with st.sidebar:

    st.title("📂 Knowledge Base")

    uploaded_files = st.file_uploader(
        "Upload PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:

        new_file_added = False

        for file in uploaded_files:

            save_path = os.path.join(
                DOCUMENT_FOLDER,
                file.name
            )

            if not os.path.exists(save_path):

                with open(save_path, "wb") as f:

                    f.write(
                        file.getbuffer()
                    )

                new_file_added = True

        if new_file_added:

            with st.spinner(
                "Building knowledge base..."
            ):

                chunks = load_documents(
                    DOCUMENT_FOLDER
                )

                create_vector_store(
                    chunks
                )

            st.success(
                "Knowledge base updated!"
            )

    st.markdown("---")

    st.subheader("📚 Uploaded PDFs")

    pdf_files = [
        f
        for f in os.listdir(
            DOCUMENT_FOLDER
        )
        if f.endswith(".pdf")
    ]

    for pdf in pdf_files:

        st.success(pdf)

# ---------- STATS ---------- #

pdf_count = len(pdf_files)

col1, col2, col3 = st.columns(3)

with col1:

    st.markdown(
        f"""
        <div class="metric-card">
            <h2>📄</h2>
            <h3>{pdf_count}</h3>
            <p>Documents</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:

    st.markdown(
        """
        <div class="metric-card">
            <h2>🤖</h2>
            <h3>Phi-3</h3>
            <p>Model</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col3:

    st.markdown(
        """
        <div class="metric-card">
            <h2>⚡</h2>
            <h3>Local AI</h3>
            <p>Processing</p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# ---------- SEARCH ---------- #

query = st.text_area(
    "🔍 Ask your question",
    placeholder="""
Example:
 Explain Bluetooth.
""",
    height=140
)

# ---------- SEARCH BUTTON ---------- #

if st.button("🚀 Ask ScholarVision"):

    if query:

        with st.spinner(
            "Thinking..."
        ):

            docs = search_documents(
                query
            )

            answer = generate_answer(
                query,
                docs
            )

        st.markdown(
            """
            ## 🧠 AI Response
            """
        )

        st.markdown(
            f"""
            <div class="answer-card">
            {answer}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <br>

            ## 📖 Sources
            """,
            unsafe_allow_html=True
        )

        for i, (doc, score) in enumerate(
            docs,
            start=1
        ):

            with st.expander(

                f"📄 Source {i}: "
                f"{doc.metadata['source_file']}"

            ):

                st.write(

                    f"Page: "
                    f"{doc.metadata.get('page', 'Unknown')}"

                )

                st.markdown("---")

                st.write(
                    doc.page_content
                )

    else:

        st.warning(
            "Please enter a question."
        )