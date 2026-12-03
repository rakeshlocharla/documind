"""All DocuMind settings in one place."""
import os

from dotenv import dotenv_values

_DOTENV = dotenv_values()


def _setting(name):
    """Return a setting from os.environ, then st.secrets, then .env."""
    value = os.environ.get(name)
    if value:
        return value
    try:
        import streamlit as st

        value = st.secrets[name]
    except Exception:  # no Streamlit, no secrets file, or no such key
        value = None
    return value or _DOTENV.get(name)


CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K = 4
MAX_SOURCE_CHUNKS = 2
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
GOOGLE_API_KEY = _setting("GOOGLE_API_KEY") or ""
GEMINI_MODEL = _setting("GEMINI_MODEL") or "gemini-3.5-flash-lite"
PERSIST_DIR = "./chroma_db"
COLLECTION = "documind"
NOT_FOUND = "Not found in the document."
TEMPERATURE = 0
MAX_RETRIES = 3
