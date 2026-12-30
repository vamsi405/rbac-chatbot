import os

from dotenv import load_dotenv

load_dotenv()

DB_DSN = os.environ["DB_DSN"]
JWT_SECRET = os.environ["JWT_SECRET"]
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")
CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen3:8b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
TOKEN_MINUTES = int(os.getenv("TOKEN_MINUTES", "30"))

if len(JWT_SECRET) < 32:
    raise RuntimeError("JWT_SECRET must be at least 32 characters")
