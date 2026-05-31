"""
backend/app/utils/cache.py
──────────────────────────
Disk-based cache for embedding vectors to avoid re-computing embeddings
for identical text chunks across runs.

Uses diskcache (SQLite-backed, file-based) for persistence.
"""

from __future__ import annotations

import hashlib
from typing import List, Optional

import diskcache
import numpy as np
from loguru import logger

from app.core.config import settings

# Global cache instance
_cache: Optional[diskcache.Cache] = None


def _get_cache() -> diskcache.Cache:
    global _cache
    if _cache is None:
        _cache = diskcache.Cache(settings.embedding_cache_dir)
        logger.info(f"Embedding cache opened at: {settings.embedding_cache_dir}")
    return _cache


def _make_key(text: str, model: str) -> str:
    """Create a stable cache key from text + model name."""
    raw = f"{model}::{text}"
    return hashlib.sha256(raw.encode()).hexdigest()


def get_cached_embedding(text: str, model: str) -> Optional[np.ndarray]:
    """Return cached embedding array or None if not present."""
    cache = _get_cache()
    key = _make_key(text, model)
    result = cache.get(key)
    if result is not None:
        logger.debug(f"Cache HIT for key={key[:12]}…")
        return np.array(result)
    return None


def set_cached_embedding(text: str, model: str, embedding: np.ndarray) -> None:
    """Store embedding array in disk cache."""
    cache = _get_cache()
    key = _make_key(text, model)
    cache.set(key, embedding.tolist())
    logger.debug(f"Cache SET for key={key[:12]}…")


def clear_cache() -> None:
    """Wipe the entire embedding cache (useful during re-ingestion)."""
    cache = _get_cache()
    cache.clear()
    logger.info("Embedding cache cleared.")
