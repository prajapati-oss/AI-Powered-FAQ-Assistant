"""
components/chat.py
Main chat UI and response routing logic.
Handles PDF intent, college RAG, and general generator intents.
"""
from __future__ import annotations

import time
import streamlit as st

from utils.db import (
    save_chat,
    search_vectors,
    load_conversation_from_question,
    find_question_paper,
)
from utils.intent import detect_intent
from utils.llm import get_llm, get_embedding_model, build_rag_chain
from utils.style_loader import inject_welcome_hero


# ── Prompt template for general Q&A ──────────────────────────────────────────

_GENERATOR_PROMPT = """\
You are an expert BCA teacher.

Rules:
- You may use general knowledge
- Explain clearly for exams
- Use structured points
- Give examples where helpful
- Complete the answer fully

Question:
{question}
"""

# ── Session state initialisation ──────────────────────────────────────────────

def _init_chat_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "selected_question_id" not in st.session_state:
        st.session_state.selected_question_id = None
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "user_id" not in st.session_state:
        st.session_state.user_id = None


# ── Intent handlers ───────────────────────────────────────────────────────────

def _handle_pdf_intent(prompt: str) -> None:
    """Search for a question paper and display a preview + download link."""
    with st.spinner("Searching for question paper…"):
        paper = find_question_paper(prompt)

    if not paper:
        st.error("❌ No matching question paper found.")
        return

    url: str | None = paper.get("file_url")
    if not url:
        st.error("❌ Paper found but no file URL available.")
        return

    # Fix incorrect S3 region in stored URLs
    if "s3.us-east-1.amazonaws.com" in url:
        url = url.replace("s3.us-east-1.amazonaws.com", "s3.ap-south-1.amazonaws.com")

    st.success(f"✅ Found: {paper.get('subject', 'Question Paper')} — {paper.get('year', '')}")
    st.markdown("### 📄 Question Paper Preview")

    viewer_url = f"https://docs.google.com/viewer?url={url}&embedded=true"
    st.components.v1.iframe(viewer_url, width=560, height=360, scrolling=True)

    st.markdown(
        f'<a href="{url}" target="_blank" class="download-btn">⬇ Download PDF</a>',
        unsafe_allow_html=True,
    )


def _handle_college_intent(prompt: str, llm) -> str:
    """Run vector search then call the LLM with retrieved context."""
    embedding_model = get_embedding_model()
    query_embedding = embedding_model.embed_query(prompt)
    results = search_vectors(query_embedding)

    if results:
        context = "\n".join(r["content"] for r in results)
        final_prompt = (
            f"Answer the question using the context below.\n\n"
            f"Context:\n{context}\n\n"
            f"Question:\n{prompt}"
        )
        return llm.invoke(final_prompt).content
    return "No relevant college information found in the knowledge base."


def _handle_generator_intent(prompt: str, llm) -> str:
    """Stream a general educational answer and return the full text."""
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""
        for chunk in llm.stream(_GENERATOR_PROMPT.format(question=prompt)):
            if hasattr(chunk, "content"):
                full_response += chunk.content
                placeholder.markdown(full_response + "▌")
                time.sleep(0.03)
        placeholder.markdown(full_response)
    return full_response


# ── Public entry point ────────────────────────────────────────────────────────

def render_chat() -> None:
    """Render the chat history and handle a new user message."""
    _init_chat_state()

    # Show welcome hero when no conversation yet
    if not st.session_state.messages:
        inject_welcome_hero()

    # Re-render conversation history
    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).markdown(msg["content"])

    # If a history item was selected, load that Q+A pair
    if st.session_state.selected_question_id and st.session_state.logged_in:
        conversation = load_conversation_from_question(
            st.session_state.user_id,
            st.session_state.selected_question_id,
        )
        for msg in conversation:
            st.chat_message(msg["role"]).markdown(msg["message"])

    # Chat input
    prompt: str | None = st.chat_input("Ask your question here…")
    if not prompt:
        return

    # Echo user message
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    if st.session_state.logged_in and st.session_state.user_id:
        save_chat(st.session_state.user_id, "user", prompt)

    # ── Route by intent ───────────────────────────────────────────────────
    try:
        intent = detect_intent(prompt)

        if intent == "pdf":
            _handle_pdf_intent(prompt)
            return

        llm = get_llm()
        if llm is None:
            st.error("LLM is not configured. Check your GROQ_API_KEY in secrets.toml.")
            return

        if intent == "college":
            answer = _handle_college_intent(prompt, llm)
            st.chat_message("assistant").markdown(answer)

        else:  # "generator"
            answer = _handle_generator_intent(prompt, llm)

        # Persist assistant reply
        st.session_state.messages.append({"role": "assistant", "content": answer})
        if st.session_state.logged_in and st.session_state.user_id:
            save_chat(st.session_state.user_id, "assistant", answer)

    except Exception as exc:
        st.error(f"An error occurred: {exc}")
