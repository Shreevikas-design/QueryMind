from ollama import chat

from src.config import APP_NAME, OLLAMA_MODEL


def _build_prompt(query: str, retrieved_docs) -> str:

    context = ""

    for doc, score in retrieved_docs:

        context += f"""
Source: {doc.metadata.get('source_file', 'unknown')}
Page: {doc.metadata.get('page', 'unknown')}

Content:
{doc.page_content}

-----------------------------------------
"""

    return f"""
You are {APP_NAME}, an academic assistant.

Answer ONLY using the provided context.

Rules:

1. Use only the uploaded documents.
2. If the answer is not present, say:
   "I could not find the answer in the uploaded documents."
3. Give a complete answer in simple language.
4. Do not invent information.

Question:

{query}

Context:

{context}

Answer:
"""


def generate_answer_stream(query: str, retrieved_docs):

    prompt = _build_prompt(query, retrieved_docs)

    try:

        stream = chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            stream=True,
        )

        for chunk in stream:

            content = chunk["message"]["content"]

            if content:
                yield content

    except Exception as exc:

        yield f"Error while generating the answer:\n{exc}"


def generate_answer(query: str, retrieved_docs) -> str:

    return "".join(
        generate_answer_stream(
            query,
            retrieved_docs,
        )
    )