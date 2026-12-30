from openai import OpenAI

from app.config import CHAT_MODEL, EMBED_MODEL, LLM_BASE_URL

# Ollama ignores the key, but the client requires one.
client = OpenAI(base_url=LLM_BASE_URL, api_key="ollama", timeout=300)


def embed(text: str, kind: str) -> str:
    """kind is 'search_query' or 'search_document' (nomic-embed-text prefixes)."""
    vector = client.embeddings.create(
        model=EMBED_MODEL, input=f"{kind}: {text}"
    ).data[0].embedding
    return str(vector)


def chat(messages: list, tools: list | None = None):
    extra = {"tools": tools} if tools else {}
    return client.chat.completions.create(
        model=CHAT_MODEL, messages=messages, temperature=0, **extra
    ).choices[0].message
