"""
backend/app/rag/embedder.py
────────────────────────────
bge-m3 embedding module — uses sentence-transformers (avoids FlagEmbedding
compatibility issues with transformers >= 5.x).

bge-m3 produces 1024-dim dense vectors suitable for cosine similarity search.
Embedding cache (diskcache) prevents redundant GPU/CPU passes across runs.
"""

from __future__ import annotations

from functools import lru_cache
from typing import List

import numpy as np
from loguru import logger

# Fix SSL certificate issues for model downloads
import ssl
import os
os.environ['CURL_CA_BUNDLE'] = ''
os.environ['REQUESTS_CA_BUNDLE'] = ''
ssl._create_default_https_context = ssl._create_unverified_context

from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.utils.cache import get_cached_embedding, set_cached_embedding


@lru_cache(maxsize=1)
def _load_embedder() -> SentenceTransformer:
    """Lazy-load the bge-m3 model via sentence-transformers (cached singleton)."""
    logger.info(f"Loading bge-m3 via sentence-transformers: {settings.embedding_model}")
    model = SentenceTransformer(
        settings.embedding_model,
        trust_remote_code=True,   # required for bge-m3 custom pooling
    )
    return model


def embed_texts(texts: List[str], use_cache: bool = True) -> np.ndarray:
    """
    Embed a list of text strings using bge-m3 dense vectors.

    Args:
        texts: List of strings to embed.
        use_cache: Use disk cache to skip already-embedded texts.

    Returns:
        np.ndarray of shape (len(texts), 1024) — float32.
    """
    model = _load_embedder()
    model_name = settings.embedding_model

    results: List[np.ndarray | None] = [None] * len(texts)
    texts_to_embed: List[str] = []
    indices_to_embed: List[int] = []

    # ── Phase 1: cache lookup ──────────────────────────────────────────────
    for i, text in enumerate(texts):
        cached = get_cached_embedding(text, model_name) if use_cache else None
        if cached is not None:
            results[i] = cached
        else:
            texts_to_embed.append(text)
            indices_to_embed.append(i)

    # ── Phase 2: batch embed uncached texts ────────────────────────────────
    if texts_to_embed:
        logger.info(f"Embedding {len(texts_to_embed)} text(s) with bge-m3 …")
        dense_vecs = model.encode(
            texts_to_embed,
            batch_size=32,
            show_progress_bar=len(texts_to_embed) > 10,
            normalize_embeddings=False,   # we normalise in FAISS pipeline
            convert_to_numpy=True,
        ).astype(np.float32)

        for local_i, global_i in enumerate(indices_to_embed):
            vec = dense_vecs[local_i]
            results[global_i] = vec
            if use_cache:
                set_cached_embedding(texts_to_embed[local_i], model_name, vec)

    return np.vstack(results).astype(np.float32)


def embed_query(query: str) -> np.ndarray:
    """Embed a single query string; returns shape (1024,)."""
    return embed_texts([query], use_cache=False)[0]
