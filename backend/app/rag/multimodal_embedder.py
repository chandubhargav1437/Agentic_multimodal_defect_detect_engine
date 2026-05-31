"""
backend/app/rag/multimodal_embedder.py
───────────────────────────────────────
Multimodal embedding combining visual features (YOLOv8) and text features (BGE-M3).

This enables semantic search across both image and text modalities,
allowing retrieval based on visual similarity + textual similarity.
"""

from __future__ import annotations

from typing import Optional

import numpy as np
from loguru import logger
from PIL import Image

from app.rag.embedder import embed_texts
from app.vision.feature_extractor import extract_visual_features


class MultimodalEmbedder:
    """
    Combines visual features from YOLOv8 and text features from BGE-M3
    into a unified multimodal embedding space.
    """
    
    def __init__(
        self,
        visual_dim: int = 512,
        text_dim: int = 1024,
        fusion_method: str = "concat"  # "concat", "weighted", "attention"
    ):
        """
        Initialize multimodal embedder.
        
        Args:
            visual_dim: Dimension of visual features (YOLOv8)
            text_dim: Dimension of text features (BGE-M3)
            fusion_method: How to combine visual and text features
                - "concat": Simple concatenation [visual; text]
                - "weighted": Weighted sum with learnable weights
                - "attention": Cross-attention fusion (future work)
        """
        self.visual_dim = visual_dim
        self.text_dim = text_dim
        self.fusion_method = fusion_method
        
        # For weighted fusion
        if fusion_method == "weighted":
            # Default weights: 40% visual, 60% text
            # Text is often more informative for defect diagnosis
            self.visual_weight = 0.4
            self.text_weight = 0.6
        
        logger.info(
            f"Initialized MultimodalEmbedder: "
            f"visual_dim={visual_dim}, text_dim={text_dim}, "
            f"fusion={fusion_method}"
        )
    
    def embed_image_text(
        self,
        image: Optional[Image.Image] = None,
        text: Optional[str] = None,
        image_bytes: Optional[bytes] = None
    ) -> np.ndarray:
        """
        Create multimodal embedding from image and/or text.
        
        Args:
            image: PIL Image (optional)
            text: Text string (optional)
            image_bytes: Image as bytes (alternative to image)
            
        Returns:
            np.ndarray: Multimodal embedding vector
            
        Note:
            - If only image provided: visual features only (padded to full dim)
            - If only text provided: text features only (padded to full dim)
            - If both provided: fused multimodal embedding
        """
        visual_features = None
        text_features = None
        
        # Extract visual features
        if image is not None:
            visual_features = extract_visual_features(image, self.visual_dim)
        elif image_bytes is not None:
            from app.vision.feature_extractor import extract_visual_features_from_bytes
            visual_features = extract_visual_features_from_bytes(image_bytes, self.visual_dim)
        
        # Extract text features
        if text is not None and text.strip():
            text_features = embed_texts([text], use_cache=False)[0]
            # Ensure correct dimension
            if len(text_features) != self.text_dim:
                logger.warning(
                    f"Text feature dim mismatch: got {len(text_features)}, "
                    f"expected {self.text_dim}"
                )
                # Resize if needed
                import cv2
                text_features = cv2.resize(
                    text_features.reshape(1, -1),
                    (self.text_dim, 1)
                ).flatten()
        
        # Fuse features based on method
        if visual_features is not None and text_features is not None:
            # Both modalities available
            embedding = self._fuse_features(visual_features, text_features)
        elif visual_features is not None:
            # Visual only
            embedding = self._pad_visual_only(visual_features)
        elif text_features is not None:
            # Text only
            embedding = self._pad_text_only(text_features)
        else:
            # No features available
            logger.warning("No image or text provided, returning zero vector")
            embedding = np.zeros(self.get_embedding_dim(), dtype=np.float32)
        
        # Normalize to unit vector
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
        
        return embedding.astype(np.float32)
    
    def _fuse_features(
        self,
        visual_features: np.ndarray,
        text_features: np.ndarray
    ) -> np.ndarray:
        """Fuse visual and text features based on fusion method."""
        
        if self.fusion_method == "concat":
            # Simple concatenation
            fused = np.concatenate([visual_features, text_features])
            
        elif self.fusion_method == "weighted":
            # Weighted combination (requires same dimension)
            # Project to common dimension first
            common_dim = min(self.visual_dim, self.text_dim)
            
            visual_proj = visual_features[:common_dim]
            text_proj = text_features[:common_dim]
            
            # Weighted sum
            fused = (
                self.visual_weight * visual_proj +
                self.text_weight * text_proj
            )
            
        else:
            # Default to concat
            fused = np.concatenate([visual_features, text_features])
        
        return fused
    
    def _pad_visual_only(self, visual_features: np.ndarray) -> np.ndarray:
        """Pad visual features when text is not available."""
        if self.fusion_method == "concat":
            # Pad with zeros for text dimension
            padding = np.zeros(self.text_dim, dtype=np.float32)
            return np.concatenate([visual_features, padding])
        else:
            # For weighted, just return visual features
            return visual_features
    
    def _pad_text_only(self, text_features: np.ndarray) -> np.ndarray:
        """Pad text features when visual is not available."""
        if self.fusion_method == "concat":
            # Pad with zeros for visual dimension
            padding = np.zeros(self.visual_dim, dtype=np.float32)
            return np.concatenate([padding, text_features])
        else:
            # For weighted, just return text features
            return text_features
    
    def get_embedding_dim(self) -> int:
        """Get the dimension of the multimodal embedding."""
        if self.fusion_method == "concat":
            return self.visual_dim + self.text_dim
        elif self.fusion_method == "weighted":
            return min(self.visual_dim, self.text_dim)
        else:
            return self.visual_dim + self.text_dim
    
    def batch_embed(
        self,
        images: Optional[list[Image.Image]] = None,
        texts: Optional[list[str]] = None
    ) -> np.ndarray:
        """
        Create multimodal embeddings for multiple image-text pairs.
        
        Args:
            images: List of PIL Images (optional)
            texts: List of text strings (optional)
            
        Returns:
            np.ndarray of shape (n, embedding_dim)
        """
        # Ensure same length
        n = max(
            len(images) if images else 0,
            len(texts) if texts else 0
        )
        
        if n == 0:
            return np.array([]).reshape(0, self.get_embedding_dim())
        
        # Pad lists if needed
        if images is None:
            images = [None] * n
        elif len(images) < n:
            images = images + [None] * (n - len(images))
        
        if texts is None:
            texts = [None] * n
        elif len(texts) < n:
            texts = texts + [None] * (n - len(texts))
        
        # Embed each pair
        embeddings = []
        for img, txt in zip(images, texts):
            emb = self.embed_image_text(image=img, text=txt)
            embeddings.append(emb)
        
        return np.vstack(embeddings)


# Global singleton instance
_multimodal_embedder: Optional[MultimodalEmbedder] = None


def get_multimodal_embedder() -> MultimodalEmbedder:
    """Get or create the global multimodal embedder instance."""
    global _multimodal_embedder
    
    if _multimodal_embedder is None:
        # Get dimensions from config
        from app.core.config import settings
        visual_dim = getattr(settings, 'visual_feature_dim', 512)
        text_dim = getattr(settings, 'text_feature_dim', 384)
        fusion_method = getattr(settings, 'fusion_method', 'concat')
        
        _multimodal_embedder = MultimodalEmbedder(
            visual_dim=visual_dim,
            text_dim=text_dim,
            fusion_method=fusion_method
        )
    
    return _multimodal_embedder


def embed_multimodal(
    image: Optional[Image.Image] = None,
    text: Optional[str] = None,
    image_bytes: Optional[bytes] = None
) -> np.ndarray:
    """
    Convenience function to create multimodal embedding.
    
    Args:
        image: PIL Image (optional)
        text: Text string (optional)
        image_bytes: Image as bytes (optional)
        
    Returns:
        np.ndarray: Multimodal embedding vector (1536-dim by default)
    """
    embedder = get_multimodal_embedder()
    return embedder.embed_image_text(image=image, text=text, image_bytes=image_bytes)
