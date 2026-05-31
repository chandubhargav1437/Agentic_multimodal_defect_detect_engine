"""
backend/app/rag/retriever.py
────────────────────────────
FAISS-based retriever.

  1. Loads the persisted FAISS index + metadata at first access.
  2. Embeds the query using bge-m3.
  3. Returns top-K relevant document chunks with similarity scores.
"""

from __future__ import annotations

import pickle
from functools import lru_cache
from pathlib import Path
from typing import List, Dict, Any, Tuple

import faiss
import numpy as np
from loguru import logger

from app.core.config import settings
from app.rag.embedder_openai import embed_texts

def embed_query(query: str) -> np.ndarray:
    """Embed a single query string."""
    return embed_texts([query], use_cache=False)[0]


def _index_path() -> Path:
    return Path(settings.faiss_index_path)


@lru_cache(maxsize=1)
def _load_index() -> Tuple[faiss.Index, List[Dict[str, Any]]]:
    """Lazy-load FAISS index and metadata from disk."""
    idx_file = _index_path() / "index.faiss"
    meta_file = _index_path() / "metadata.pkl"

    if not idx_file.exists():
        raise FileNotFoundError(
            f"FAISS index not found at {idx_file}. "
            "Run `python scripts/ingest_docs.py` first."
        )

    logger.info(f"Loading FAISS index from {idx_file} …")
    index = faiss.read_index(str(idx_file))

    with open(meta_file, "rb") as f:
        metadata = pickle.load(f)

    logger.info(f"Index loaded — {index.ntotal} vectors, {len(metadata)} chunks.")
    return index, metadata


def retrieve(
    query: str,
    top_k: int | None = None,
    score_threshold: float | None = None,
) -> List[Dict[str, Any]]:
    """
    Retrieve top-K relevant chunks for a query.

    Args:
        query: Natural-language query string.
        top_k: Number of results to return (default: settings.top_k_retrieval).
        score_threshold: Minimum cosine similarity score (default: settings.retrieval_score_threshold).

    Returns:
        List of chunk dicts with added 'score' key, sorted by score descending.
        Returns [] if no relevant chunks found above threshold or if embedding fails.
    """
    k = top_k or settings.top_k_retrieval
    threshold = score_threshold if score_threshold is not None else settings.retrieval_score_threshold

    try:
        index, metadata = _load_index()

        # ── Embed query ────────────────────────────────────────────────────────
        try:
            query_vec = embed_query(query).reshape(1, -1).astype(np.float32)
            faiss.normalize_L2(query_vec)
        except Exception as e:
            logger.error(f"Failed to embed query: {e}")
            logger.warning("Returning empty results due to embedding failure")
            return []

        # ── Search ─────────────────────────────────────────────────────────────
        scores, indices = index.search(query_vec, k)

        results: List[Dict[str, Any]] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1 or score < threshold:
                continue
            chunk = dict(metadata[idx])
            chunk["score"] = float(score)
            results.append(chunk)

        logger.info(
            f"Retrieval for query={query[:60]!r}: "
            f"{len(results)}/{k} chunks above threshold={threshold}"
        )
        return results
    
    except Exception as e:
        logger.error(f"Retrieval failed: {e}")
        logger.warning("Returning empty results due to retrieval failure")
        return []


def format_context(chunks: List[Dict[str, Any]]) -> str:
    """
    Format retrieved chunks into a single context string for the LLM prompt.
    """
    if not chunks:
        return "No relevant knowledge-base articles found."

    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(
            f"[Source {i}: {chunk['title']} | Score: {chunk['score']:.3f}]\n"
            f"{chunk['text']}"
        )
    return "\n\n---\n\n".join(parts)
