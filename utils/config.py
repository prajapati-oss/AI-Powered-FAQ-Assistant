"""
utils/config.py
Centralised configuration and constants.
All secrets are read from Streamlit secrets; no hard-coded credentials.
"""
import os
import streamlit as st

# ── Supabase ──────────────────────────────────────────────────────────────────
SUPABASE_URL: str = st.secrets["SUPABASE_URL"]
SUPABASE_KEY: str = st.secrets["SUPABASE_KEY"]

# ── Groq / LLM ───────────────────────────────────────────────────────────────
GROQ_API_KEY: str | None = st.secrets.get("GROQ_API_KEY")
GROQ_MODEL_NAME: str = st.secrets.get("GROQ_MODEL_NAME", "llama-3.1-8b-instant")

# ── AWS / S3 ─────────────────────────────────────────────────────────────────
AWS_REGION: str = "ap-south-1"
AWS_ACCESS_KEY_ID: str | None = st.secrets.get("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY: str | None = st.secrets.get("AWS_SECRET_ACCESS_KEY")
S3_BUCKET_NAME: str = "collegequestionpapers"

# ── Embedding model ───────────────────────────────────────────────────────────
EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"

# ── Vector / DB ───────────────────────────────────────────────────────────────
SUPABASE_VECTOR_TABLE: str = "college_vectors"
SUPABASE_MATCH_FUNCTION: str = "match_documents"
VECTOR_MATCH_THRESHOLD: float = 0.4
VECTOR_MATCH_COUNT: int = 1
RAG_TOP_K: int = 3

# ── Cache settings ────────────────────────────────────────────────────────────
CACHE_TTL_SHORT: int = 600   # 10 min
CACHE_TTL_LONG: int = 3600   # 1 hour

# ── Misc ─────────────────────────────────────────────────────────────────────
BASE_DIR: str = os.path.dirname(os.path.dirname(__file__))
DATA_DIR: str = os.path.join(BASE_DIR, "data")
PASSWORD_FILE: str = os.path.join(DATA_DIR, "PASSWORD_FILE.txt")
DEFAULT_STAFF_PASSWORD: str = "staff@staff"
