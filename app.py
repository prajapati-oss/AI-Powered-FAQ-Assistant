"""
app.py
Entry point for the College Assistant Streamlit application.

Project structure
─────────────────
college_assistant/
├── app.py                   ← this file
├── requirements.txt
├── .streamlit/
│   └── secrets.toml         ← credentials (never commit)
├── assets/
│   └── styles.css           ← all CSS in one place
├── data/                    ← image assets (gitignored)
│   ├── adrian-infernus-GLf7bAwCdYg-unsplash.jpg
│   ├── Screenshot 2025-11-26 231110.png
│   ├── msitmlogo2-removebg-preview.png
│   ├── MSITM-Cboat_logo_design2-removebg-preview.png
│   └── PASSWORD_FILE.txt    ← auto-created on first run
├── utils/
│   ├── config.py            ← constants & secrets
│   ├── cache.py             ← TTL cache decorator
│   ├── intent.py            ← query intent detection
│   ├── db.py                ← Supabase operations
│   ├── llm.py               ← LLM & RAG chain
│   ├── auth.py              ← user & staff auth
│   ├── file_utils.py        ← base64, loaders, S3 upload
│   └── style_loader.py      ← CSS + bg-image injection
└── components/
    ├── header.py            ← top banner & disclaimer
    ├── sidebar.py           ← full sidebar UI
    └── chat.py              ← chat window & intent routing

Run locally
───────────
    pip install -r requirements.txt
    streamlit run app.py
"""
import asyncio
import os

import streamlit as st

# Fix asyncio event-loop issue with some Streamlit versions
asyncio.set_event_loop(asyncio.new_event_loop())
os.environ["STREAMLIT_SERVER_FILE_WATCHER_TYPE"] = "none"

# ── Page config must be the very first Streamlit call ────────────────────────
st.set_page_config(page_title="Ask Your Assistant", layout="wide")

# ── Application components ────────────────────────────────────────────────────
from utils.config import DATA_DIR                          # noqa: E402
from utils.style_loader import inject_css                  # noqa: E402
from components.header import render_header, render_disclaimer  # noqa: E402
from components.sidebar import render_sidebar              # noqa: E402
from components.chat import render_chat                    # noqa: E402


def main() -> None:
    # 1. Inject global CSS + background image
    bg_image = os.path.join(DATA_DIR, "adrian-infernus-GLf7bAwCdYg-unsplash.jpg")
    inject_css(bg_image_path=bg_image)

    # 2. Fixed top banner (college header image)
    render_header()

    # 3. Bottom disclaimer strip
    render_disclaimer()

    # 4. Sidebar (auth, upload, history, navigation)
    render_sidebar()

    # 5. Main chat window
    render_chat()


if __name__ == "__main__":
    main()
