"""Settings and model creation. All configuration comes from environment variables (.env)."""

import os

from dotenv import load_dotenv

load_dotenv()

GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_STEPS = int(os.getenv("MAX_STEPS", "10"))  # recursion limit: max graph steps per question


def get_llm():
    """Create the Groq chat model. Imported lazily so tests can run without a key."""
    from langchain_groq import ChatGroq

    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("GROQ_API_KEY is not set. Copy .env.example to .env and add your key.")

    return ChatGroq(model=GROQ_MODEL, temperature=0, max_retries=2, timeout=60)
