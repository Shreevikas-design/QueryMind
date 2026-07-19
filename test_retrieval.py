from src.ingestion import load_documents
from src.retrieval import create_vector_store

chunks = load_documents("data/documents")

db = create_vector_store(chunks)

print("Vector database created successfully!")