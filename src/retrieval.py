from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

DB_PATH = "data/chroma_db"

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def create_vector_store(chunks):

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=DB_PATH
    )

    return vector_store


def load_vector_store():

    return Chroma(
        persist_directory=DB_PATH,
        embedding_function=embedding_model
    )


def search_documents(query, k=5):

    vector_store = load_vector_store()

    results = vector_store.similarity_search_with_score(
        query,
        k=k
    )

    return results