"""
Alternative embedder using OpenAI API (no local model download needed).
This bypasses SSL certificate issues with HuggingFace downloads.
"""

from __future__ import annotations

from functools import lru_cache
from typing import List

import numpy as np
from loguru import logger
from openai import OpenAI

from app.core.config import settings
from app.utils.cache import get_cached_embedding, set_cached_embedding

_client: OpenAI | None = None


@lru_cache(maxsize=1)
def _get_openai_client() -> OpenAI:
    """Get or create OpenAI client."""
    global _client
    if _client is None:
        logger.info("Initializing OpenAI client for embeddings")
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def embed_texts(texts: List[str], use_cache: bool = True) -> np.ndarray:
    """
    Embed a list of texts using OpenAI's text-embedding-3-small model.
    
    Args:
        texts: List of strings to embed
        use_cache: Whether to use disk cache
        
    Returns:
        np.ndarray of shape (len(texts), 1536) - OpenAI embedding dimension
    """
    if not texts:
        return np.array([])
    
    client = _get_openai_client()
    model_name = "text-embedding-3-small"
    
    embeddings = []
    cache_hits = 0
    cache_misses = 0
    
    for text in texts:
        # Check cache first
        if use_cache:
            cached = get_cached_embedding(text, model_name)
            if cached is not None:
                embeddings.append(cached)
                cache_hits += 1
                continue
        
        # Generate embedding via API
        try:
            response = client.embeddings.create(
                model=model_name,
                input=text
            )
            embedding = np.array(response.data[0].embedding, dtype=np.float32)
            embeddings.append(embedding)
            cache_misses += 1
            
            # Cache the result
            if use_cache:
                set_cached_embedding(text, model_name, embedding)
                
        except Exception as e:
            logger.error(f"Failed to embed text: {e}")
            # Return zero vector as fallback
            embeddings.append(np.zeros(1536, dtype=np.float32))
    
    logger.info(
        f"Embedded {len(texts)} texts "
        f"(cache hits: {cache_hits}, misses: {cache_misses})"
    )
    
    return np.array(embeddings, dtype=np.float32)


def get_embedding_dim() -> int:
    """Return the embedding dimension for OpenAI text-embedding-3-small."""
    return 1536
