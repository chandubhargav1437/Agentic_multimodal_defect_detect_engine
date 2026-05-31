"""
backend/app/rag/multimodal_retriever.py
────────────────────────────────────────
Multimodal FAISS-based retriever supporting both image and text queries.

Enables semantic search using:
- Visual features from YOLOv8 (wafer defect appearance)
- Text features from BGE-M3 (defect descriptions)
- Combined multimodal embeddings

This allows queries like:
- "Show me similar defects" (image-based)
- "Find scratches" (text-based)
- Image + "What causes this?" (multimodal)
"""

from __future__ import annotations

import pickle
from functools import lru_cache
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional

import faiss
import numpy as np
from loguru import logger
from PIL import Image

from app.core.config import settings
from app.rag.multimodal_embedder import embed_multimodal, get_multimodal_embedder


def _multimodal_index_path() -> Path:
    """Path to multimodal FAISS index."""
    return Path(settings.faiss_index_path) / "multimodal"


@lru_cache(maxsize=1)
def _load_multimodal_index() -> Tuple[Optional[faiss.Index], List[Dict[str, Any]]]:
    """
    Lazy-load multimodal FAISS index and metadata from disk.
    
    Returns:
        (index, metadata) tuple, or (None, []) if index doesn't exist
    """
    idx_file = _multimodal_index_path() / "index.faiss"
    meta_file = _multimodal_index_path() / "metadata.pkl"

    if not idx_file.exists():
        logger.warning(
            f"Multimodal FAISS index not found at {idx_file}. "
            "Falling back to text-only retrieval. "
            "Run ingestion script to create multimodal index."
        )
        return None, []

    try:
        logger.info(f"Loading multimodal FAISS index from {idx_file} …")
        index = faiss.read_index(str(idx_file))

        with open(meta_file, "rb") as f:
            metadata = pickle.load(f)

        logger.info(
            f"Multimodal index loaded — {index.ntotal} vectors, "
            f"{len(metadata)} chunks."
        )
        return index, metadata
    
    except Exception as e:
        logger.error(f"Failed to load multimodal index: {e}")
        return None, []


def retrieve_multimodal(
    image: Optional[Image.Image] = None,
    text: Optional[str] = None,
    image_bytes: Optional[bytes] = None,
    top_k: int | None = None,
    score_threshold: float | None = None,
) -> List[Dict[str, Any]]:
    """
    Retrieve relevant chunks using multimodal query (image + text).
    
    Args:
        image: PIL Image for visual query (optional)
        text: Text query string (optional)
        image_bytes: Image as bytes (alternative to image)
        top_k: Number of results to return
        score_threshold: Minimum similarity score
        
    Returns:
        List of chunk dicts with added 'score' key, sorted by score descending.
        Returns [] if no relevant chunks found or if index unavailable.
        
    Examples:
        # Image-only query
        retrieve_multimodal(image=wafer_image)
        
        # Text-only query
        retrieve_multimodal(text="scratch defects")
        
        # Multimodal query (best)
        retrieve_multimodal(image=wafer_image, text="What causes this?")
    """
    k = top_k or settings.top_k_retrieval
    threshold = score_threshold if score_threshold is not None else settings.retrieval_score_threshold

    # Load multimodal index
    index, metadata = _load_multimodal_index()
    
    if index is None or len(metadata) == 0:
        logger.warning("Multimodal index unavailable, returning empty results")
        return []

    try:
        # Create multimodal query embedding
        logger.info(
            f"Creating multimodal query embedding: "
            f"image={'yes' if (image or image_bytes) else 'no'}, "
            f"text={'yes' if text else 'no'}"
        )
        
        query_vec = embed_multimodal(
            image=image,
            text=text,
            image_bytes=image_bytes
        ).reshape(1, -1).astype(np.float32)
        
        # Normalize for cosine similarity
        faiss.normalize_L2(query_vec)
        
        # Search
        scores, indices = index.search(query_vec, k)
        
        # Filter and format results
        results: List[Dict[str, Any]] = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1 or score < threshold:
                continue
            chunk = dict(metadata[idx])
            chunk["score"] = float(score)
            results.append(chunk)
        
        logger.info(
            f"Multimodal retrieval: {len(results)}/{k} chunks "
            f"above threshold={threshold}"
        )
        return results
    
    except Exception as e:
        logger.error(f"Multimodal retrieval failed: {e}")
        return []


def retrieve_by_image(
    image: Image.Image,
    top_k: int = 5,
    score_threshold: float = 0.45
) -> List[Dict[str, Any]]:
    """
    Retrieve similar defects based on visual appearance only.
    
    Args:
        image: PIL Image of wafer defect
        top_k: Number of similar defects to return
        score_threshold: Minimum similarity score
        
    Returns:
        List of similar defect documents
    """
    return retrieve_multimodal(
        image=image,
        text=None,
        top_k=top_k,
        score_threshold=score_threshold
    )


def retrieve_by_text(
    text: str,
    top_k: int = 5,
    score_threshold: float = 0.45
) -> List[Dict[str, Any]]:
    """
    Retrieve defects based on text description only.
    
    Args:
        text: Text query describing defect
        top_k: Number of results to return
        score_threshold: Minimum similarity score
        
    Returns:
        List of relevant defect documents
    """
    return retrieve_multimodal(
        image=None,
        text=text,
        top_k=top_k,
        score_threshold=score_threshold
    )


def retrieve_hybrid(
    image: Image.Image,
    text: str,
    top_k: int = 5,
    score_threshold: float = 0.45
) -> List[Dict[str, Any]]:
    """
    Retrieve using both visual and textual information (best performance).
    
    Args:
        image: PIL Image of wafer defect
        text: Text query or description
        top_k: Number of results to return
        score_threshold: Minimum similarity score
        
    Returns:
        List of relevant defect documents
    """
    return retrieve_multimodal(
        image=image,
        text=text,
        top_k=top_k,
        score_threshold=score_threshold
    )


def format_multimodal_context(chunks: List[Dict[str, Any]]) -> str:
    """
    Format retrieved chunks into context string for LLM prompt.
    
    Args:
        chunks: List of retrieved document chunks
        
    Returns:
        Formatted context string
    """
    if not chunks:
        return "No relevant knowledge-base articles found."

    parts = []
    for i, chunk in enumerate(chunks, 1):
        # Check if chunk has image information
        has_image = chunk.get("has_image", False)
        image_marker = " [📷 with image]" if has_image else ""
        
        parts.append(
            f"[Source {i}: {chunk['title']}{image_marker} | Score: {chunk['score']:.3f}]\n"
            f"{chunk['text']}"
        )
    
    return "\n\n---\n\n".join(parts)


def check_multimodal_index_exists() -> bool:
    """Check if multimodal index has been created."""
    idx_file = _multimodal_index_path() / "index.faiss"
    return idx_file.exists()


def get_multimodal_index_stats() -> Dict[str, Any]:
    """Get statistics about the multimodal index."""
    index, metadata = _load_multimodal_index()
    
    if index is None:
        return {
            "exists": False,
            "num_vectors": 0,
            "num_chunks": 0,
            "embedding_dim": 0
        }
    
    embedder = get_multimodal_embedder()
    
    return {
        "exists": True,
        "num_vectors": index.ntotal,
        "num_chunks": len(metadata),
        "embedding_dim": embedder.get_embedding_dim(),
        "visual_dim": embedder.visual_dim,
        "text_dim": embedder.text_dim,
        "fusion_method": embedder.fusion_method
    }
