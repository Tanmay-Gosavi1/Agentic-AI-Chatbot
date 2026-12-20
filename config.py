from dotenv import load_dotenv
from pathlib import Path
load_dotenv()

BASE_URL = Path(__file__).parent

LLM_MODEL = 'gemini-3.5-flash-lite'
EMBEDDING_MODEL = 'gemini-embdeding-2'