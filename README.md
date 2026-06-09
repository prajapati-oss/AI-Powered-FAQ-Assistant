# 🎓 College Assistant — AI-Powered Chatbot

A Streamlit application that helps college students find question papers, get college information, and receive AI-powered academic answers.

---

## 📁 Project Structure

```
college_assistant/
├── app.py                        ← Entry point
├── requirements.txt
├── .gitignore
├── .streamlit/
│   └── secrets.toml              ← Credentials (DO NOT commit)
├── assets/
│   └── styles.css                ← All CSS styles
├── data/                         ← Image assets (add your own)
│   ├── adrian-infernus-GLf7bAwCdYg-unsplash.jpg   ← Background image
│   ├── Screenshot 2025-11-26 231110.png            ← Top banner
│   ├── msitmlogo2-removebg-preview.png             ← MSITM logo
│   └── MSITM-Cboat_logo_design2-removebg-preview.png
├── utils/
│   ├── config.py                 ← Constants & secret loading
│   ├── cache.py                  ← TTL cache decorator
│   ├── intent.py                 ← Query intent detection
│   ├── db.py                     ← All Supabase operations
│   ├── llm.py                    ← LLM & RAG chain factory
│   ├── auth.py                   ← User & staff authentication
│   ├── file_utils.py             ← File loaders, S3 upload
│   └── style_loader.py           ← CSS injection helper
└── components/
    ├── header.py                 ← Top banner & disclaimer
    ├── sidebar.py                ← Full sidebar UI
    └── chat.py                   ← Chat window & routing
```

---

## ⚙️ Setup

### 1. Clone / download the project
```bash
git clone <your-repo>
cd college_assistant
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure secrets
Edit `.streamlit/secrets.toml` and fill in your credentials:
```toml
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_KEY = "your-supabase-anon-key"
GROQ_API_KEY = "your-groq-api-key"
GROQ_MODEL_NAME = "llama-3.1-8b-instant"
AWS_ACCESS_KEY_ID = "your-aws-access-key"
AWS_SECRET_ACCESS_KEY = "your-aws-secret-key"
```

### 5. Add image assets
Place your image files inside the `data/` folder:
- `adrian-infernus-GLf7bAwCdYg-unsplash.jpg` — background
- `Screenshot 2025-11-26 231110.png` — top banner
- `msitmlogo2-removebg-preview.png` — MSITM circle icon
- `MSITM-Cboat_logo_design2-removebg-preview.png` — chatbot logo

### 6. Run the app
```bash
streamlit run app.py
```

---

## 🗄️ Supabase Tables Required

| Table | Purpose |
|---|---|
| `question_papers` | Metadata for uploaded PDFs |
| `college_vectors` | Embeddings for college info RAG |
| `chat_history` | Persisted user conversations |
| `profiles` | Registered user profiles |

Supabase RPC function `match_documents` must also exist for vector search.

---

## 🔐 Security Notes

- **Never commit** `.streamlit/secrets.toml` or `data/PASSWORD_FILE.txt`
- The `.gitignore` is pre-configured to exclude these
- Staff passwords are stored locally in `data/PASSWORD_FILE.txt` (change default on first run)

---

## 🤖 Features

- **PDF Question Papers** — Fuzzy-search by course, semester, subject, year
- **College RAG** — Vector similarity search over uploaded college documents
- **General Q&A** — Streamed answers from Groq LLaMA for academic topics
- **Staff Upload** — Password-protected panel to upload question papers and internal docs
- **User Auth** — Register / login / logout via Supabase Auth
- **Chat History** — Persistent per-user conversation history
