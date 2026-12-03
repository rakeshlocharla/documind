"""All DocuMind settings in one place."""
import os

from dotenv import load_dotenv

load_dotenv()

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K = 4
MAX_SOURCE_CHUNKS = 2
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
PERSIST_DIR = "./chroma_db"
COLLECTION = "documind"
NOT_FOUND = "Not found in the document."
TEMPERATURE = 0
MAX_RETRIES = 3
