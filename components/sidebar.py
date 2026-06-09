"""
components/sidebar.py
Sidebar UI — MSITM logo block at top + nav + auth/upload/history panels.
"""
from __future__ import annotations
import os
import streamlit as st
from langchain_huggingface import HuggingFaceEmbeddings

from utils.auth import (
    restore_session, register_user, login_user,
    logout_user, load_staff_password, save_staff_password,
)
from utils.db import load_chat_history, insert_vectors
from utils.file_utils import image_to_base64, load_and_chunk_file, upload_question_paper
from utils.config import DATA_DIR, EMBEDDING_MODEL_NAME


# ── Session defaults ──────────────────────────────────────────────────────────

def _init_session_defaults() -> None:
    defaults = {
        "logged_in": False,
        "user_id": None,
        "user_email": None,
        "show_login": False,
        "show_history": False,
        "show_staff_login": False,
        "staff_mode": False,
        "staff_auth": False,
        "upload_done": False,
        "selected_question_id": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ── Logo block (rendered INSIDE st.sidebar) ───────────────────────────────────

def _render_sidebar_logo() -> None:
    """
    Renders the MSITM circular logo + brand name at the very top of the
    sidebar, exactly matching the uploaded screenshot.
    """
    icon_path = os.path.join(DATA_DIR, "msitmlogo2-removebg-preview.png")
    cboat_path = os.path.join(DATA_DIR, "MSITM-Cboat_logo_design2-removebg-preview.png")

    # Build logo img tag
    if os.path.exists(icon_path):
        b64 = image_to_base64(icon_path)
        img_tag = f'<img src="data:image/png;base64,{b64}" alt="MSITM Logo">'
    else:
        # Fallback placeholder circle
        img_tag = '<div style="width:62px;height:62px;border-radius:50%;background:#87CEEB;display:flex;align-items:center;justify-content:center;font-size:24px;">🎓</div>'

    st.markdown(f"""
    <div class="sb-logo-block">
        {img_tag}
        <div class="sb-brand">
            <span class="sb-title">MSITM<span class="sb-accent">-Cboat</span></span>
            <span class="sb-sub">Academic Assistant</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Cboat logo below nav (optional decorative)
    if os.path.exists(cboat_path):
        cb64 = image_to_base64(cboat_path)
        st.markdown(f"""
        <div class="sb-cboat">
            <img src="data:image/png;base64,{cb64}" alt="Cboat Logo">
        </div>
        """, unsafe_allow_html=True)


# ── User auth panel ───────────────────────────────────────────────────────────

def _render_user_auth() -> None:
    if not st.session_state.logged_in:
        tab_reg, tab_log, tab_out = st.tabs(["Register", "Login", "Logout"])

        with tab_reg:
            with st.form("register_form"):
                name     = st.text_input("Full Name")
                email    = st.text_input("Email")
                password = st.text_input("Password", type="password")
                roll_id  = st.text_input("Roll ID", placeholder="1AB2C3")
                course   = st.text_input("Course", placeholder="BCA / BBA / O Level")
                if st.form_submit_button("Register"):
                    if not all([name, email, password, roll_id, course]):
                        st.error("Please fill all fields.")
                    else:
                        try:
                            register_user(email, password, name, roll_id, course)
                            st.success("✅ Registered! Please log in.")
                        except Exception as exc:
                            st.error(str(exc))

        with tab_log:
            with st.form("login_form"):
                email    = st.text_input("Email")
                password = st.text_input("Password", type="password")
                if st.form_submit_button("Login"):
                    if not email or not password:
                        st.error("Enter email and password.")
                    else:
                        try:
                            res = login_user(email, password)
                            if res.user:
                                st.session_state.logged_in   = True
                                st.session_state.user_id     = res.user.id
                                st.session_state.user_email  = res.user.email
                                st.success(f"Welcome {res.user.email} 👋")
                                st.rerun()
                        except Exception:
                            st.error("❌ Invalid credentials.")

        with tab_out:
            st.info("You are not logged in.")
    else:
        st.success(f"✅ {st.session_state.user_email}")
        st.button("Logout", on_click=logout_user)


# ── Staff login + upload ──────────────────────────────────────────────────────

def _render_staff_login() -> None:
    stored = load_staff_password()
    col_login, col_change = st.tabs(["Login", "Change Password"])

    with col_login:
        pw = st.text_input("Staff Password", type="password", key="staff_pw_input")
        if st.button("Login", key="staff_login_btn"):
            if pw == stored:
                st.session_state.staff_auth = True
                st.success("✅ Access granted")
            else:
                st.error("Wrong password.")

    with col_change:
        old     = st.text_input("Old Password",     type="password", key="old_pw")
        new     = st.text_input("New Password",     type="password", key="new_pw")
        confirm = st.text_input("Confirm Password", type="password", key="confirm_pw")
        if st.button("Update Password", key="update_pw_btn"):
            if old != stored:       st.error("Old password incorrect.")
            elif new != confirm:    st.error("Passwords do not match.")
            elif len(new) < 6:      st.error("Minimum 6 characters.")
            else:
                save_staff_password(new)
                st.success("Password updated.")


def _render_upload_panel() -> None:
    tab_qp, tab_int = st.tabs(["Question Papers", "Internal Info"])

    with tab_qp:
        st.subheader("Upload Question Paper")
        uploaded_file = st.file_uploader("Select PDF", type=["pdf", "png", "jpg"], key="qp_upload")
        cols = st.columns(5)
        course   = cols[0].selectbox("Course",   ["BCA","BBA","O Level","CCC","Tally","BSc","BA"])
        semester = cols[1].selectbox("Semester", [1,2,3,4,5,6])
        subject  = cols[2].text_input("Subject")
        year     = cols[3].selectbox("Year",     ["2021","2022","2023","2024","2025","2026"])
        doc_type = cols[4].selectbox("Type",     ["Question Paper","Notice","Syllabus","Circular"])

        if st.button("Upload", key="upload_qp_btn"):
            if uploaded_file and subject:
                if upload_question_paper(uploaded_file, subject, course, semester, year, doc_type):
                    st.success("✅ Uploaded successfully.")
            else:
                st.error("Select a file and enter subject.")

    with tab_int:
        st.subheader("Upload Internal Documents")
        internal_file = st.file_uploader("PDF / TXT / CSV", type=["pdf","txt","csv"], key="int_upload")
        if internal_file:
            with st.spinner("Processing…"):
                try:
                    chunks = load_and_chunk_file(internal_file)
                    emb    = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
                    vectors = [{
                        "content":   doc.page_content,
                        "metadata":  {"source": "upload"},
                        "embedding": emb.embed_query(doc.page_content),
                    } for doc in chunks]
                    st.session_state["_pending_vectors"] = vectors
                    st.info(f"Ready: {len(vectors)} chunks.")
                except Exception as exc:
                    st.error(f"Failed: {exc}")

        if st.button("Store Vectors", key="upload_vec_btn"):
            vecs = st.session_state.pop("_pending_vectors", [])
            if vecs:
                insert_vectors(vecs)
                st.success("✅ Stored in vector database.")
            else:
                st.warning("Process a file first.")


# ── How-to instructions ───────────────────────────────────────────────────────

def _render_instructions() -> None:
    with st.expander("📖 How to Use", expanded=True):
        st.markdown("""
**Start a Conversation** — Type naturally in the chat box.

**Question Papers** — Ask *"BCA 3rd sem paper 2024"* to get a PDF preview and download link.

**College Info** — Ask about fees, admissions, placements, hostel, faculty, and more.

**Academic Help** — Ask any subject question; the assistant answers in structured detail.

**Follow-Up** — Say *"explain more"* — context is remembered within the session.
        """)


# ── Chat history ──────────────────────────────────────────────────────────────

def _render_chat_history() -> None:
    if st.session_state.logged_in and st.session_state.user_id:
        hist = load_chat_history(st.session_state.user_id)
        if not hist:
            st.info("No chat history yet.")
        else:
            for item in hist:
                label = (item["message"][:38] + "…") if len(item["message"]) > 38 else item["message"]
                if st.button(label, key=f"hist_{item['id']}"):
                    st.session_state.selected_question_id = item["id"]
    else:
        st.info("Log in to view your chat history.")


# ── PUBLIC ENTRY POINT ────────────────────────────────────────────────────────

def render_sidebar() -> None:
    """Render the full sidebar. Called once from app.py."""
    _init_session_defaults()
    restore_session()

    with st.sidebar:
        # ── 1. Logo block at the very top ─────────────────────────────────
        _render_sidebar_logo()

        # ── 2. Navigation buttons (matching screenshot order) ─────────────
        if st.button("👤  Admin",             key="admin_btn"):
            st.session_state.show_login = not st.session_state.show_login

        if st.button("🆕  New Chat",           key="new_chat_btn"):
            st.session_state.messages = []
            st.rerun()

        if st.button("🔍  Search Chat",        key="search_btn"):
            st.session_state.show_history = not st.session_state.show_history

        if st.button("📘  How to use it",      key="how_btn"):
            _render_instructions()

        if st.button("💬  Your Chat",          key="hist_btn"):
            st.session_state.show_history = not st.session_state.show_history

        if st.button("🎓  College Staff",      key="staff_btn"):
            st.session_state.show_staff_login = True
            st.session_state.staff_mode       = True

        # ── 3. Conditional panels ─────────────────────────────────────────
        if st.session_state.show_login:
            st.markdown("---")
            _render_user_auth()

        if st.session_state.show_history:
            st.markdown("---")
            st.subheader("Chat History")
            _render_chat_history()

        if st.session_state.get("show_staff_login") and not st.session_state.staff_auth:
            st.markdown("---")
            st.subheader("🔐 Staff Login")
            _render_staff_login()

        if st.session_state.staff_auth and st.session_state.staff_mode:
            st.markdown("---")
            st.subheader("📂 Upload Panel")
            _render_upload_panel()
