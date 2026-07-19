from src.ingestion import load_documents

chunks = load_documents("data/documents")

print("\n--------------------")

print(chunks[0].metadata)

print("\n--------------------")

print(chunks[0].page_content[:500])