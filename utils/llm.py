"""
utils/llm.py
LLM initialisation (Groq) and RAG chain builder.
"""
from __future__ import annotations

import streamlit as st
from langchain.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import SupabaseVectorStore

from utils.config import (
    GROQ_API_KEY,
    GROQ_MODEL_NAME,
    EMBEDDING_MODEL_NAME,
    SUPABASE_VECTOR_TABLE,
    SUPABASE_MATCH_FUNCTION,
    RAG_TOP_K,
    CACHE_TTL_LONG,
)
from utils.db import get_supabase

try:
    from langchain_groq import ChatGroq
except ImportError:
    ChatGroq = None  # type: ignore[assignment,misc]


# ── Embedding model (shared) ──────────────────────────────────────────────────

@st.cache_resource(ttl=CACHE_TTL_LONG)
def get_embedding_model() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)


# ── LLM ───────────────────────────────────────────────────────────────────────

@st.cache_resource(ttl=CACHE_TTL_LONG)
def get_llm():
    """Return a configured ChatGroq instance, or None on failure."""
    if not GROQ_API_KEY:
        st.error("❌ GROQ_API_KEY is missing in secrets.toml")
        return None
    if ChatGroq is None:
        st.error("❌ langchain-groq not installed. Run: pip install langchain-groq")
        return None
    try:
        return ChatGroq(
            model=GROQ_MODEL_NAME,
            temperature=0.5,
            api_key=GROQ_API_KEY,
            max_tokens=800,
        )
    except Exception as exc:
        st.error(f"LLM initialisation failed: {exc}")
        return None


# ── Vector store ──────────────────────────────────────────────────────────────

@st.cache_resource(ttl=CACHE_TTL_LONG)
def get_vectorstore() -> SupabaseVectorStore | None:
    """Load the Supabase vector store, cached for the session."""
    try:
        return SupabaseVectorStore(
            client=get_supabase(),
            embedding=get_embedding_model(),
            table_name=SUPABASE_VECTOR_TABLE,
            query_name=SUPABASE_MATCH_FUNCTION,
        )
    except Exception as exc:
        st.warning(f"Vectorstore unavailable: {exc}")
        return None


# ── RAG chain ─────────────────────────────────────────────────────────────────

_SYSTEM_PROMPT = (
    "You are a college academic assistant. "
    "Answer primarily using the provided CONTEXT extracted from documents. "
    "Always look into the context first and base your answer on it. "
    "If the answer is clearly found in the context, use only that information. "
    "If the context has partial information, expand slightly but stay aligned with it. "
    "Only if the context does NOT contain the answer at all, use general academic knowledge. "
    "If the user asks for a list or questions, generate the COMPLETE list. "
    "Never stop early. Number each point clearly. "
    "If the answer is unavailable anywhere, say: "
    "'This information is not available in the provided documents.'"
)

_RAG_PROMPT = ChatPromptTemplate.from_messages([
    ("system", _SYSTEM_PROMPT),
    ("human", "Question: {input}\n\nContext:\n{context}"),
])


def build_rag_chain(llm):
    """Return a LangChain retrieval-augmented chain, or None."""
    db = get_vectorstore()
    if db is None or llm is None:
        return None
    combiner = create_stuff_documents_chain(llm, _RAG_PROMPT)
    return create_retrieval_chain(db.as_retriever(search_kwargs={"k": RAG_TOP_K}), combiner)
