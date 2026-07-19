"""
Answer generation for QueryMind.

The original version called ollama.chat() once, blocking, and had no error
handling at all -- if the Ollama server wasn't running or the model wasn't
pulled, the user would see a raw stack trace. It also branded the assistant
"ScholarVision" instead of "QueryMind", left over from an earlier project
name. This version streams tokens and raises friendly, actionable errors.
"""

from ollama import chat

from src.config import APP_NAME, OLLAMA_MODEL, SYSTEM_PROMPT_TEMPLATE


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
    return SYSTEM_PROMPT_TEMPLATE.format(app_name=APP_NAME, context=context, query=query)


def generate_answer_stream(query: str, retrieved_docs):
    """
    Yield answer text chunks as they arrive from Ollama.
    Raises RuntimeError with a friendly, actionable message if Ollama isn't
    reachable or the model isn't available, instead of a raw connection error.
    """
    prompt = _build_prompt(query, retrieved_docs)

    try:
        stream = chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
        )
        for part in stream:
            token = part.get("message", {}).get("content", "") if isinstance(part, dict) else part.message.content
            if token:
                yield token

    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(
            f"Couldn't reach Ollama or the '{OLLAMA_MODEL}' model. "
            f"Make sure Ollama is running (`ollama serve`) and the model is "
            f"pulled (`ollama pull {OLLAMA_MODEL}`)."
        ) from exc


def generate_answer(query: str, retrieved_docs) -> str:
    """Non-streaming convenience wrapper, kept for scripts/tests."""
    return "".join(generate_answer_stream(query, retrieved_docs))
