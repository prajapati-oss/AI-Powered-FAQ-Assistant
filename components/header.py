"""
components/header.py
Top banner (college logo) and bottom disclaimer strip.
"""
from __future__ import annotations

import os
import streamlit as st

from utils.file_utils import image_to_base64
from utils.config import DATA_DIR


def render_header() -> None:
    """Inject the fixed top banner image."""
    banner_path = os.path.join(DATA_DIR, "Screenshot 2025-11-26 231110.png")
    if not os.path.exists(banner_path):
        return  # Skip silently if the image asset is not present

    b64 = image_to_base64(banner_path)
    st.markdown(
        f"""
        <div class="top-banner">
            <img src="data:image/png;base64,{b64}" alt="College Banner">
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_disclaimer() -> None:
    """Inject the bottom disclaimer strip."""
    st.markdown(
        """
        <div class="bottom-strip">
            <p>⚠️ This chatbot can make mistakes. Please verify important information.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
