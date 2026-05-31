"""
backend/app/rag/ingest_multimodal.py
─────────────────────────────────────
Build multimodal FAISS index from knowledge base documents.

This script:
1. Loads knowledge base documents (text + optional images)
2. Extracts visual features using YOLOv8
3. Extracts text features using BGE-M3
4. Combines into multimodal embeddings
5. Builds FAISS index for fast similarity search
6. Saves index and metadata to disk

Run this after updating the knowledge base to rebuild the multimodal index.
"""

from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import List, Dict, Any

import faiss
import numpy as np
from loguru import logger
from PIL import Image

from app.core.config import settings
from app.rag.multimodal_embedder import get_multimodal_embedder


def load_knowledge_base() -> List[Dict[str, Any]]:
    """
    Load knowledge base documents from JSON file.
    
    Returns:
        List of document dicts with 'title', 'text', and optional 'image_path'
    """
    # settings.knowledge_base_path already includes the filename
    kb_path = Path(settings.knowledge_base_path)
    
    if not kb_path.exists():
        raise FileNotFoundError(f"Knowledge base not found: {kb_path}")
    
    with open(kb_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Flatten into chunks
    chunks = []
    for entry in data:
        # Handle both old format (with separate fields) and new format (with content field)
        if "content" in entry:
            # New format - single content field
            chunk = {
                "title": entry.get("title", "Unknown"),
                "text": entry.get("content", ""),
                "defect_type": entry.get("category", "unknown"),
                "section": "Full Content",
                "keywords": entry.get("keywords", []),
                "image_path": entry.get("image_path"),
                "has_image": "image_path" in entry and entry["image_path"] is not None
            }
            chunks.append(chunk)
        else:
            # Old format - separate sections
            defect_type = entry.get("defect_type", "Unknown")
            
            # Create chunk for each section
            sections = [
                ("Symptoms", entry.get("symptoms", "")),
                ("Root Cause", entry.get("root_cause", "")),
                ("Remediation", entry.get("remediation", "")),
                ("Safety", entry.get("safety_warnings", "")),
            ]
            
            for section_name, section_text in sections:
                if section_text:
                    chunk = {
                        "title": f"{defect_type} - {section_name}",
                        "text": section_text,
                        "defect_type": defect_type,
                        "section": section_name,
                        "image_path": entry.get("image_path"),
                        "has_image": "image_path" in entry and entry["image_path"] is not None
                    }
                    chunks.append(chunk)
    
    logger.info(f"Loaded {len(chunks)} chunks from knowledge base")
    return chunks


def build_multimodal_index(chunks: List[Dict[str, Any]]) -> tuple[faiss.Index, List[Dict[str, Any]]]:
    """
    Build FAISS index from knowledge base chunks with multimodal embeddings.
    
    Args:
        chunks: List of document chunks
        
    Returns:
        (faiss_index, metadata) tuple
    """
    embedder = get_multimodal_embedder()
    embedding_dim = embedder.get_embedding_dim()
    
    logger.info(f"Building multimodal FAISS index with dim={embedding_dim}")
    
    # Create embeddings for all chunks
    embeddings = []
    metadata = []
    
    for i, chunk in enumerate(chunks):
        logger.info(f"Processing chunk {i+1}/{len(chunks)}: {chunk['title']}")
        
        # Load image if available
        image = None
        if chunk.get("image_path"):
            try:
                img_path = Path(chunk["image_path"])
                if img_path.exists():
                    image = Image.open(img_path)
                    logger.debug(f"  Loaded image: {img_path}")
                else:
                    logger.warning(f"  Image not found: {img_path}")
            except Exception as e:
                logger.error(f"  Failed to load image: {e}")
        
        # Create multimodal embedding
        text = chunk["text"]
        embedding = embedder.embed_image_text(image=image, text=text)
        
        embeddings.append(embedding)
        metadata.append(chunk)
    
    # Stack embeddings into matrix
    embeddings_matrix = np.vstack(embeddings).astype(np.float32)
    
    logger.info(f"Created embeddings matrix: shape={embeddings_matrix.shape}")
    
    # Normalize for cosine similarity
    faiss.normalize_L2(embeddings_matrix)
    
    # Build FAISS index (Flat for exact search)
    index = faiss.IndexFlatIP(embedding_dim)  # Inner Product = cosine similarity after normalization
    index.add(embeddings_matrix)
    
    logger.success(f"Built FAISS index with {index.ntotal} vectors")
    
    return index, metadata


def save_multimodal_index(index: faiss.Index, metadata: List[Dict[str, Any]]) -> None:
    """
    Save FAISS index and metadata to disk.
    
    Args:
        index: FAISS index
        metadata: List of chunk metadata dicts
    """
    output_dir = Path(settings.faiss_index_path) / "multimodal"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    idx_file = output_dir / "index.faiss"
    meta_file = output_dir / "metadata.pkl"
    
    # Save FAISS index
    faiss.write_index(index, str(idx_file))
    logger.info(f"Saved FAISS index to {idx_file}")
    
    # Save metadata
    with open(meta_file, "wb") as f:
        pickle.dump(metadata, f)
    logger.info(f"Saved metadata to {meta_file}")
    
    logger.success(f"Multimodal index saved to {output_dir}")


def main():
    """Main ingestion pipeline."""
    logger.info("=" * 60)
    logger.info("MULTIMODAL KNOWLEDGE BASE INGESTION")
    logger.info("=" * 60)
    
    try:
        # Step 1: Load knowledge base
        logger.info("\n[Step 1/3] Loading knowledge base...")
        chunks = load_knowledge_base()
        
        # Step 2: Build multimodal index
        logger.info("\n[Step 2/3] Building multimodal FAISS index...")
        index, metadata = build_multimodal_index(chunks)
        
        # Step 3: Save index
        logger.info("\n[Step 3/3] Saving multimodal index...")
        save_multimodal_index(index, metadata)
        
        logger.success("\n✅ Multimodal index creation complete!")
        logger.info(f"   - Total vectors: {index.ntotal}")
        logger.info(f"   - Embedding dimension: {index.d}")
        logger.info(f"   - Metadata chunks: {len(metadata)}")
        
        # Print statistics
        embedder = get_multimodal_embedder()
        logger.info(f"\n📊 Multimodal Configuration:")
        logger.info(f"   - Visual features (YOLOv8): {embedder.visual_dim}-dim")
        logger.info(f"   - Text features (BGE-M3): {embedder.text_dim}-dim")
        logger.info(f"   - Fusion method: {embedder.fusion_method}")
        logger.info(f"   - Total embedding: {embedder.get_embedding_dim()}-dim")
        
    except Exception as e:
        logger.error(f"❌ Ingestion failed: {e}")
        raise


if __name__ == "__main__":
    main()
