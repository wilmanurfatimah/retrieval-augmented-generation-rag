import os
from dotenv import load_dotenv

# =====================================================
# LOAD ENV
# =====================================================
load_dotenv()

# =====================================================
# 1. API KEY
# =====================================================
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY belum di-set di .env!")

# =====================================================
# 2. ENDPOINT OPENROUTER
# =====================================================
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# =====================================================
# 3. MODEL LLM
# =====================================================
LLM_MODEL = "meta-llama/llama-3.1-8b-instruct"

# =====================================================
# 4. CHUNKING SETTINGS
# =====================================================
CHUNK_SIZE = 200
CHUNK_OVERLAP = 50

# =====================================================
# 5. RAG SETTINGS
# =====================================================
TOP_K = 5
RELEVANCE_THRESHOLD = 0.2  # Lowered from 0.35 to 0.2 for better retrieval
MAX_CONTEXT_CHARS = 3000

# =====================================================
# 6. DATABASE SETTINGS (POSTGRESQL)
# =====================================================
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASSWORD")

if not all([DB_NAME, DB_USER, DB_PASS]):
    raise ValueError("Konfigurasi database belum lengkap di .env!")