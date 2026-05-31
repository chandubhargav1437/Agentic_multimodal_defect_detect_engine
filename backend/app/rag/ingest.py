"""
backend/app/rag/ingest.py
─────────────────────────
Document ingestion pipeline:

  1. Load JSON knowledge-base file
  2. Chunk each article into smaller passages
  3. Embed chunks with bge-m3
  4. Build a FAISS index
  5. Persist index + metadata to disk

Run this once (or again when you update the KB):
  python scripts/ingest_docs.py
"""

from __future__ import annotations

import json
import os
import pickle
from pathlib import Path
from typing import List, Dict, Any

import faiss
import numpy as np
from loguru import logger

from app.core.config import settings
from app.rag.embedder_openai import embed_texts, get_embedding_dim


# ── Chunking ──────────────────────────────────────────────────────────────────
CHUNK_SIZE = 512       # characters per chunk
CHUNK_OVERLAP = 64     # character overlap to preserve context


def _chunk_text(text: str) -> List[str]:
    """Split text into overlapping character-based chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunks.append(text[start:end].strip())
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return [c for c in chunks if c]   # remove empties


# ── Ingestion ─────────────────────────────────────────────────────────────────

def load_knowledge_base(path: str) -> List[Dict[str, Any]]:
    """
    Load the JSON knowledge-base.

    Expected format (list of objects):
    [
      {
        "title": "Scratch Defect Diagnosis",
        "category": "surface_scratch",
        "content": "Full troubleshooting text …",
        "keywords": ["scratch", "surface", "coating"]
      },
      …
    ]
    """
    with open(path, "r", encoding="utf-8") as f:
        docs = json.load(f)
    logger.info(f"Loaded {len(docs)} documents from {path}")
    return docs


def build_faiss_index(docs: List[Dict[str, Any]]) -> None:
    """
    Build and save a FAISS flat-IP index from the knowledge-base documents.

    Saves two files under settings.faiss_index_path/:
      - index.faiss  : FAISS index binary
      - metadata.pkl : list of chunk metadata dicts
    """
    index_dir = Path(settings.faiss_index_path)
    index_dir.mkdir(parents=True, exist_ok=True)

    all_chunks: List[str] = []
    all_meta: List[Dict[str, Any]] = []

    for doc in docs:
        content = doc.get("content", "")
        chunks = _chunk_text(content)
        for i, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            all_meta.append({
                "title": doc.get("title", ""),
                "category": doc.get("category", ""),
                "keywords": doc.get("keywords", []),
                "chunk_index": i,
                "text": chunk,
            })

    logger.info(f"Total chunks to index: {len(all_chunks)}")

    # ── Embed ──────────────────────────────────────────────────────────────
    embeddings = embed_texts(all_chunks, use_cache=True)   # (N, dim)

    # ── Normalise for inner-product cosine similarity ──────────────────────
    faiss.normalize_L2(embeddings)

    dim = get_embedding_dim()  # OpenAI: 1536
    index = faiss.IndexFlatIP(dim)   # Inner-product = cosine after normalisation
    index.add(embeddings)

    # ── Persist ───────────────────────────────────────────────────────────
    faiss.write_index(index, str(index_dir / "index.faiss"))
    with open(index_dir / "metadata.pkl", "wb") as f:
        pickle.dump(all_meta, f)

    logger.success(
        f"FAISS index saved to {index_dir}/ "
        f"({index.ntotal} vectors, dim={dim})"
    )


def run_ingestion() -> None:
    """Full pipeline: load KB → chunk → embed → index → save."""
    docs = load_knowledge_base(settings.knowledge_base_path)
    build_faiss_index(docs)
