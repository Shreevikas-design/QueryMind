from src.retrieval import search_documents

query = input("Ask a question: ")

results = search_documents(query)

print("\nRESULTS\n")

for i, (doc, score) in enumerate(results, 1):

    print(f"\nResult {i}")
    print("-" * 50)

    print("File:", doc.metadata["source_file"])

    print("Page:", doc.metadata.get("page"))

    print("Score:", score)

    print()

    print(doc.page_content[:400])