# config.py — Central configuration. All tuneable parameters live here.

import os
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────────────────
#  LLM — OpenRouter
# ─────────────────────────────────────────────────────────
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

# To switch models: change this line or set LLM_MODEL in .env
#   Free:   "mistralai/mistral-7b-instruct"
#           "google/gemma-3-27b-it"
#           "deepseek/deepseek-r1"
#   Paid:   "openai/gpt-4o-mini"
LLM_MODEL = os.getenv("LLM_MODEL", "mistralai/mistral-7b-instruct")

# ─────────────────────────────────────────────────────────
#  Embeddings & Vector Store
# ─────────────────────────────────────────────────────────
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHROMA_DB_PATH  = "./chroma_db"
COLLECTION_NAME = "bhiv_docs"
TOP_K_RESULTS   = 4

# ─────────────────────────────────────────────────────────
#  Chunking
# ─────────────────────────────────────────────────────────
CHUNK_SIZE    = 500
CHUNK_OVERLAP = 100

# ─────────────────────────────────────────────────────────
#  Governance — Confidence Thresholds
# ─────────────────────────────────────────────────────────
CONFIDENCE_HIGH     = 0.85   # No flag
CONFIDENCE_MODERATE = 0.70   # REVIEW_RECOMMENDED
CONFIDENCE_LOW      = 0.50   # HUMAN_REVIEW_REQUIRED
# Below CONFIDENCE_LOW → suppress output, return NO_ANSWER_LOW_CONFIDENCE

# ─────────────────────────────────────────────────────────
#  App
# ─────────────────────────────────────────────────────────
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
DATA_DIR    = "./data/documents"
APP_VERSION = "1.0.0"
SYSTEM_CLASS = "A"  # Advisory (see governance_framework.md for A/B/C)
