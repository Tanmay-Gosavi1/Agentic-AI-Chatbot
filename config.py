from pathlib import Path

BASE_URL = Path(__file__).parent

DEFAULT_LLM_MODEL = 'gemini-3.5-flash-lite'
EMBEDDING_MODEL = 'gemini-embdeding-2'

CHUNK_SIZE = 900
CHUNK_OVERLAP = 150