from ollama import chat


def generate_answer(query, retrieved_docs):

    context = ""

    for doc, score in retrieved_docs:

        context += f"""
Source: {doc.metadata['source_file']}
Page: {doc.metadata.get('page')}

Content:
{doc.page_content}

-----------------------------------------
"""

    prompt = f"""
You are ScholarVision AI.

Rules:

1. Answer ONLY from the provided context.
2. Never use outside knowledge.
3. If the answer is unavailable, say:
   "I could not find the answer in the uploaded documents."
4. Keep the answer concise.

Context:

{context}

Question:

{query}

Answer:
"""

    response = chat(
        model="phi3:mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.message.content