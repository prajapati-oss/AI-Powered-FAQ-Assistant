"""
utils/style_loader.py
CSS injection + background photo + welcome hero.
The hero uses st.components.v1.html so it renders as actual HTML,
not raw markup text in a chat bubble.
"""
from __future__ import annotations
import os
import streamlit as st
import streamlit.components.v1 as components
from utils.file_utils import image_to_base64

_CSS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "styles.css")


def inject_css(bg_image_path: str | None = None) -> None:
    """Inject stylesheet and optional background photo."""
    with open(_CSS_PATH, "r", encoding="utf-8") as f:
        css = f.read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

    if bg_image_path and os.path.exists(bg_image_path):
        ext = os.path.splitext(bg_image_path)[1].lower().replace(".", "")
        mime = "jpeg" if ext in ("jpg", "jpeg") else ext
        b64 = image_to_base64(bg_image_path)
        st.markdown(f"""
        <style>
        [data-testid="stAppViewContainer"] {{
            background-image:
                linear-gradient(135deg,
                    rgba(140,200,235,0.42) 0%,
                    rgba(170,190,220,0.30) 40%,
                    rgba(210,170,230,0.38) 75%,
                    rgba(235,165,210,0.42) 100%),
                url("data:image/{mime};base64,{b64}") !important;
            background-size: cover !important;
            background-position: center !important;
            background-attachment: fixed !important;
            background-blend-mode: overlay !important;
        }}
        </style>""", unsafe_allow_html=True)


def inject_welcome_hero() -> None:
    """
    Welcome hero rendered via st.components.v1.html so it displays
    as real HTML — not raw markup text in a chat bubble.
    """
    html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Poppins:wght@700;800&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Inter', sans-serif;
    background: transparent;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    padding: 20px;
  }
  .hero {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    width: 100%;
    max-width: 720px;
    padding: 40px 28px 44px;
    background: rgba(8, 14, 40, 0.74);
    border-radius: 24px;
    border: 1px solid rgba(255,255,255,0.10);
    backdrop-filter: blur(16px);
    box-shadow: 0 12px 60px rgba(0,0,0,0.35);
  }
  .icon-ring {
    width: 84px;
    height: 84px;
    border-radius: 50%;
    background: linear-gradient(135deg, #b8f5a0, #64ffda, #a0e0f5);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 38px;
    margin-bottom: 24px;
    box-shadow: 0 8px 36px rgba(100,255,200,0.30), 0 0 0 7px rgba(255,255,255,0.12);
    animation: float 3s ease-in-out infinite;
  }
  @keyframes float {
    0%, 100% { transform: translateY(0); }
    50%       { transform: translateY(-9px); }
  }
  h1 {
    font-family: 'Poppins', sans-serif;
    font-size: 36px;
    font-weight: 800;
    color: #f0b429;
    margin-bottom: 12px;
    letter-spacing: -0.5px;
  }
  .subtitle {
    font-size: 16px;
    color: rgba(255,255,255,0.65);
    line-height: 1.65;
    margin-bottom: 36px;
    max-width: 400px;
  }
  .cards {
    display: flex;
    gap: 14px;
    flex-wrap: wrap;
    justify-content: center;
  }
  .card {
    background: rgba(18, 28, 60, 0.78);
    border: 1px solid rgba(255,255,255,0.11);
    border-radius: 14px;
    padding: 16px 20px;
    text-align: left;
    min-width: 170px;
    max-width: 195px;
    transition: transform 0.2s, box-shadow 0.2s;
    cursor: default;
  }
  .card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 28px rgba(0,0,0,0.30);
  }
  .card-label {
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .card-example {
    font-size: 12.5px;
    color: rgba(255,255,255,0.50);
    line-height: 1.5;
  }
  .gold  .card-label { color: #f0b429; }
  .teal  .card-label { color: #64ffda; }
  .white .card-label { color: #e8eaf6; }
</style>
</head>
<body>
  <div class="hero">
    <div class="icon-ring">&#127891;</div>
    <h1>MSITM Assistant</h1>
    <p class="subtitle">
      Ask about question papers, college info, courses,<br>or any academic topic.
    </p>
    <div class="cards">
      <div class="card gold">
        <div class="card-label">&#128196; Question Papers</div>
        <div class="card-example">"BCA 3rd sem paper 2024"</div>
      </div>
      <div class="card teal">
        <div class="card-label">&#127963; College Info</div>
        <div class="card-example">"What are admission fees?"</div>
      </div>
      <div class="card white">
        <div class="card-label">&#128161; Academic Help</div>
        <div class="card-example">"Explain inheritance in OOP"</div>
      </div>
    </div>
  </div>
</body>
</html>
"""
    components.html(html, height=460, scrolling=False)
