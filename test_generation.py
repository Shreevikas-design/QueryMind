from src.retrieval import search_documents
from src.generation import generate_answer

query = input("Ask a question: ")

docs = search_documents(query)

answer = generate_answer(query, docs)

print("\n")
print("=" * 70)

print(answer)

print("=" * 70)

print("\nSources:\n")

for doc, score in docs:

    print(
        f"{doc.metadata['source_file']} "
        f"(page {doc.metadata.get('page')})"
    )