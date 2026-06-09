"""
utils/auth.py
Supabase authentication helpers: register, login, logout, session restore.
Also handles staff password file read/write.
"""
from __future__ import annotations

import os
import streamlit as st

from utils.config import PASSWORD_FILE, DEFAULT_STAFF_PASSWORD, DATA_DIR
from utils.db import get_supabase


# ── Supabase user auth ────────────────────────────────────────────────────────

def restore_session() -> None:
    """Restore Supabase session from cookie/token if present."""
    try:
        user = get_supabase().auth.get_user()
        if user and user.user:
            st.session_state.logged_in = True
            st.session_state.user_id = user.user.id
            st.session_state.user_email = user.user.email
    except Exception:
        pass  # No active session — that is fine


def register_user(email: str, password: str, name: str, roll_id: str, course: str) -> bool:
    """Sign up and create a profile row. Returns True on success."""
    auth_res = get_supabase().auth.sign_up({"email": email, "password": password})
    if auth_res.user:
        get_supabase().table("profiles").insert({
            "id": auth_res.user.id,
            "name": name,
            "roll_id": roll_id,
            "course": course,
        }).execute()
        return True
    return False


def login_user(email: str, password: str):
    """Sign in and return the Supabase auth response."""
    return get_supabase().auth.sign_in_with_password({"email": email, "password": password})


def logout_user() -> None:
    """Sign out and clear session state."""
    get_supabase().auth.sign_out()
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.user_email = None
    st.rerun()


# ── Staff password file ───────────────────────────────────────────────────────

def _ensure_data_dir() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)


def load_staff_password() -> str:
    """Read the staff password from file. Creates the file with default if absent."""
    _ensure_data_dir()
    if not os.path.exists(PASSWORD_FILE):
        with open(PASSWORD_FILE, "w", encoding="utf-8") as f:
            f.write(DEFAULT_STAFF_PASSWORD)
    with open(PASSWORD_FILE, "r", encoding="utf-8") as f:
        return f.read().strip()


def save_staff_password(new_password: str) -> None:
    """Overwrite the staff password file."""
    _ensure_data_dir()
    with open(PASSWORD_FILE, "w", encoding="utf-8") as f:
        f.write(new_password)
