"""
Vector store access for QueryMind.
"""

import streamlit as st
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

from src.config import (
    CHROMA_DB_PATH,
    DEFAULT_RETRIEVAL_K,
    EMBEDDING_MODEL,
)


@st.cache_resource(show_spinner=False)
def get_embedding_model() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )


@st.cache_resource(show_spinner=False)
def get_vector_store() -> Chroma:
    return Chroma(
        persist_directory=CHROMA_DB_PATH,
        embedding_function=get_embedding_model(),
    )


def add_chunks(chunks):

    if not chunks:
        return

    get_vector_store().add_documents(chunks)


def search_documents(
    query: str,
    filters: dict = None,
    k: int = None,
):
    """
    Search the vector database with optional metadata filters
    and remove duplicate chunks.
    """

    k = k or DEFAULT_RETRIEVAL_K

    try:

        store = get_vector_store()

        where_filter = None

        if filters:

            where_filter = {}

            for key, value in filters.items():

                if value:

                    where_filter[key] = {
                        "$eq": value
                    }

        # Fetch extra results first
        results = store.similarity_search_with_score(
            query=query,
            k=k * 2,
            filter=where_filter,
        )

        # Remove duplicates
        seen = set()
        unique_results = []

        for doc, score in results:

            key = (
                doc.metadata.get("source_file"),
                doc.metadata.get("page"),
                doc.page_content[:100],
            )

            if key not in seen:

                seen.add(key)

                unique_results.append(
                    (doc, score)
                )

        return unique_results[:k]

    except Exception as exc:

        raise RuntimeError(
            "Couldn't search the knowledge base."
        ) from exc