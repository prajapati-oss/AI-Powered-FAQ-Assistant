"""
utils/db.py
All Supabase database operations in one place.
- Supabase client initialisation
- Question-paper fuzzy search
- Vector store operations (insert, search)
- Chat history (save, load)
"""
from __future__ import annotations

import re
import streamlit as st
from supabase import create_client, Client
from fuzzywuzzy import fuzz

from utils.config import (
    SUPABASE_URL,
    SUPABASE_KEY,
    SUPABASE_VECTOR_TABLE,
    SUPABASE_MATCH_FUNCTION,
    VECTOR_MATCH_THRESHOLD,
    VECTOR_MATCH_COUNT,
)
from utils.cache import timed_cache


# ── Supabase singleton ────────────────────────────────────────────────────────

@st.cache_resource
def get_supabase() -> Client:
    """Return a cached Supabase client (connection reused across re-runs)."""
    try:
        return create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as exc:
        st.error(f"Supabase initialisation failed: {exc}")
        st.stop()


# ── Question-paper search ─────────────────────────────────────────────────────

def _extract_course(query: str) -> str | None:
    if "bca" in query:
        return "bca"
    if "bba" in query:
        return "bba"
    if "tally" in query:
        return "tally"
    if "o level" in query or "olevel" in query:
        return "o level"
    return None


def _extract_semester(query: str) -> str | None:
    patterns = [
        r"(\d+)(?:st|nd|rd|th)?\s*(?:sem|semester)",
        r"sem(?:ester)?\s*(\d+)",
        r"(\d)\s*(?:sem|semester)",
    ]
    for pattern in patterns:
        m = re.search(pattern, query)
        if m:
            return m.group(1)

    # Fallback: single digit in isolation
    m = re.search(r"\b([1-8])\b", query)
    return m.group(1) if m else None


def _extract_year(query: str) -> str | None:
    m = re.search(r"\b(20\d{2})\b", query)
    return m.group(1) if m else None


def _clean_subject(raw: str, course: str | None) -> str:
    _NOISE = {
        "pdf", "question", "paper", "previous", "year", "sem", "semester",
        "give", "show", "find", "me", "need", "want", "download", "get",
        "bca", "bba",
    }
    subject = raw
    if course:
        subject = subject.replace(course, "")
    for word in _NOISE:
        subject = subject.replace(word, "")
    subject = re.sub(r"\b\d\b", "", subject)
    return re.sub(r"\s+", " ", subject).strip()


@timed_cache(ttl_seconds=600)
def find_question_paper(prompt: str) -> dict | None:
    """
    Fuzzy-search Supabase for the best-matching question paper.
    Returns the paper dict or None if nothing relevant is found.
    """
    if not prompt or not prompt.strip():
        return None

    client = get_supabase()
    q = prompt.lower()
    course = _extract_course(q)
    semester = _extract_semester(q)
    year = _extract_year(q)
    subject = _clean_subject(q, course)

    try:
        query = client.table("question_papers").select("*")
        if course:
            query = query.eq("course", course)
        if semester:
            query = query.eq("semester", int(semester))

        papers = query.execute().data or []

        if not papers:
            papers = client.table("question_papers").select("*").execute().data or []

        if not papers:
            return None

        best_match: dict | None = None
        best_score: float = 0
        year_matches: list[dict] = []

        for paper in papers:
            score: float = 0

            if course and paper.get("course", "").lower() == course:
                score += 40
            if semester and str(paper.get("semester", "")) == semester:
                score += 30

            paper_year = str(paper.get("year", ""))
            if year and paper_year == year:
                score += 40
                # Immediate return when year + subject both match well
                if subject and fuzz.partial_ratio(subject, paper.get("subject", "").lower()) > 60:
                    return paper
            elif year and paper_year:
                score += 5

            paper_subject = paper.get("subject", "").lower()
            if subject and paper_subject:
                subject_score = fuzz.partial_ratio(subject, paper_subject)
                score += subject_score * 0.7

                if semester and course and fuzz.partial_ratio(subject, paper_subject) > 70:
                    year_matches.append(
                        {"paper": paper, "year": paper_year, "subject_score": subject_score}
                    )

            if paper.get("doc_type", "").lower() in {"question paper", "question_paper"}:
                score += 20

            if score > best_score and score > 20:
                best_score = score
                best_match = paper

        # Prefer exact-year hit when multiple high-scoring subjects exist
        if year and len(year_matches) > 1:
            for match in year_matches:
                if match["year"] == year:
                    return match["paper"]

        return best_match

    except Exception as exc:
        st.error(f"Database error: {exc}")
        return None


# ── Vector store helpers ──────────────────────────────────────────────────────

def insert_vectors(vectors: list[dict]) -> None:
    """Insert embedding vectors into Supabase."""
    get_supabase().table(SUPABASE_VECTOR_TABLE).insert(vectors).execute()


@timed_cache(ttl_seconds=600)
def search_vectors(query_embedding: list[float]) -> list[dict]:
    """Run a nearest-neighbour search via the Supabase RPC function."""
    response = (
        get_supabase()
        .rpc(
            SUPABASE_MATCH_FUNCTION,
            {
                "query_embedding": query_embedding,
                "match_threshold": VECTOR_MATCH_THRESHOLD,
                "match_count": VECTOR_MATCH_COUNT,
            },
        )
        .execute()
    )
    return response.data or []


# ── Chat history ──────────────────────────────────────────────────────────────

def save_chat(user_id: str, role: str, message: str) -> None:
    """Persist a single chat message to Supabase."""
    try:
        get_supabase().table("chat_history").insert(
            {"user_id": user_id, "role": role, "message": message}
        ).execute()
    except Exception as exc:
        st.warning(f"Could not save chat: {exc}")


def load_chat_history(user_id: str) -> list[dict]:
    """Return all chat messages for a user, ordered by time."""
    res = (
        get_supabase()
        .table("chat_history")
        .select("id, role, message, created_at")
        .eq("user_id", user_id)
        .order("created_at", desc=False)
        .execute()
    )
    return res.data or []


def load_conversation_from_question(user_id: str, question_id: str) -> list[dict]:
    """Load a single question + its assistant reply by question_id."""
    try:
        result = (
            get_supabase()
            .table("chat_history")
            .select("id, role, message, created_at")
            .eq("user_id", user_id)
            .order("created_at", desc=False)
            .execute()
        )
        msgs = result.data or []
        conversation: list[dict] = []
        found = False
        for msg in msgs:
            if msg["id"] == question_id:
                conversation.append(msg)
                found = True
            elif found and len(conversation) == 1:
                conversation.append(msg)
                break
        return conversation
    except Exception as exc:
        st.error(f"Error loading conversation: {exc}")
        return []
