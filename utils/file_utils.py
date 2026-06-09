"""
utils/file_utils.py
File handling utilities: base64 encoding, document loaders, S3 upload.
"""
from __future__ import annotations

import base64
import os
import tempfile
import uuid
from datetime import datetime

import streamlit as st
from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from utils.config import (
    AWS_ACCESS_KEY_ID,
    AWS_SECRET_ACCESS_KEY,
    AWS_REGION,
    S3_BUCKET_NAME,
)
from utils.db import get_supabase


# ── Base64 helpers ────────────────────────────────────────────────────────────

def image_to_base64(path: str) -> str:
    """Return the base64-encoded content of an image file."""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


# ── Document loading & chunking ───────────────────────────────────────────────

def load_and_chunk_file(uploaded_file) -> list:
    """
    Load an uploaded Streamlit file (PDF / TXT / CSV) and return
    text chunks suitable for embedding.
    """
    with tempfile.NamedTemporaryFile(delete=False, suffix=_suffix(uploaded_file.name)) as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    try:
        mime = uploaded_file.type
        if mime == "application/pdf":
            loader = PyPDFLoader(tmp_path)
        elif mime == "text/plain":
            loader = TextLoader(tmp_path)
        else:
            loader = CSVLoader(tmp_path)

        documents = loader.load()
        splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
        return splitter.split_documents(documents)
    finally:
        os.unlink(tmp_path)


def _suffix(filename: str) -> str:
    _, ext = os.path.splitext(filename)
    return ext or ".tmp"


# ── S3 upload ─────────────────────────────────────────────────────────────────

def _get_s3_client():
    """Lazy-import boto3 and return an S3 client."""
    try:
        import boto3  # noqa: PLC0415
        return boto3.client(
            "s3",
            region_name=AWS_REGION,
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        )
    except ImportError:
        st.error("boto3 is not installed. Run: pip install boto3")
        return None


def upload_question_paper(
    uploaded_file,
    subject: str,
    course: str,
    semester: int,
    year: str,
    doc_type: str,
) -> bool:
    """
    Upload a question-paper file to S3 and save its metadata to Supabase.
    Returns True on success.
    """
    s3 = _get_s3_client()
    if s3 is None:
        return False

    unique_id = str(uuid.uuid4())
    file_name = f"{year}/{semester}/{unique_id}.pdf"

    try:
        s3.upload_fileobj(uploaded_file, S3_BUCKET_NAME, file_name)
        file_url = f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{file_name}"

        get_supabase().table("question_papers").insert({
            "subject": subject,
            "semester": semester,
            "course": course,
            "year": year,
            "doc_type": doc_type,
            "file_url": file_url,
            "s3_key": file_name,
            "uploaded_at": datetime.utcnow().isoformat(),
        }).execute()

        return True
    except Exception as exc:
        st.error(f"Upload failed: {exc}")
        return False
