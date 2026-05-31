"""
backend/app/vision/feature_extractor.py
────────────────────────────────────────
YOLOv8 visual feature extraction for multimodal retrieval.

Extracts deep features from YOLOv8 backbone (before detection head)
to create image embeddings that can be combined with text embeddings
for multimodal semantic search.
"""

from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import torch
from loguru import logger
from PIL import Image
from ultralytics import YOLO

from app.core.config import settings


@lru_cache(maxsize=1)
def _load_yolo_for_features() -> Optional[YOLO]:
    """Load YOLOv8 model for feature extraction (cached singleton)."""
    model_path = settings.yolo_model_path

    if not Path(model_path).exists():
        logger.warning(f"Model not found at {model_path!r}. Using yolov8n.pt")
        model_path = "yolov8n.pt"

    try:
        logger.info(f"Loading YOLOv8 for feature extraction: {model_path}")
        model = YOLO(model_path)
        return model
    except Exception as e:
        logger.error(f"Failed to load YOLOv8 for features: {e}")
        return None


def extract_visual_features(image: Image.Image, feature_dim: int = 512) -> np.ndarray:
    """
    Extract visual features from image using YOLOv8 backbone.
    
    Args:
        image: PIL Image to extract features from
        feature_dim: Target dimension for feature vector (default 512)
        
    Returns:
        np.ndarray of shape (feature_dim,) - normalized feature vector
        
    Process:
        1. Load YOLOv8 model
        2. Extract features from backbone (before detection head)
        3. Apply global average pooling
        4. Normalize to unit vector
    """
    model = _load_yolo_for_features()
    
    if model is None:
        logger.warning("YOLOv8 unavailable for feature extraction, returning zero vector")
        return np.zeros(feature_dim, dtype=np.float32)
    
    try:
        # Convert PIL to numpy BGR (OpenCV format)
        img_rgb = np.array(image.convert("RGB"))
        img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)
        
        # Resize to YOLOv8 input size (640x640)
        img_resized = cv2.resize(img_bgr, (640, 640))
        
        # Convert to tensor and normalize
        img_tensor = torch.from_numpy(img_resized).permute(2, 0, 1).float() / 255.0
        img_tensor = img_tensor.unsqueeze(0)  # Add batch dimension
        
        # Move to same device as model
        device = next(model.model.parameters()).device
        img_tensor = img_tensor.to(device)
        
        # Extract features from backbone
        with torch.no_grad():
            # Get features from the last layer before detection head
            # YOLOv8 backbone outputs features at multiple scales
            # We use the deepest features (smallest spatial resolution, highest semantic level)
            features = model.model.model[:10](img_tensor)  # First 10 layers = backbone
            
            # Global Average Pooling to get fixed-size vector
            # features shape: (1, C, H, W) -> (1, C)
            pooled = torch.nn.functional.adaptive_avg_pool2d(features, (1, 1))
            feature_vector = pooled.squeeze().cpu().numpy()
            
            # Resize to target dimension if needed
            if len(feature_vector) != feature_dim:
                # Use linear interpolation to resize
                feature_vector = cv2.resize(
                    feature_vector.reshape(1, -1), 
                    (feature_dim, 1)
                ).flatten()
            
            # Normalize to unit vector
            norm = np.linalg.norm(feature_vector)
            if norm > 0:
                feature_vector = feature_vector / norm
            
            logger.debug(f"Extracted visual features: shape={feature_vector.shape}, norm={np.linalg.norm(feature_vector):.3f}")
            
            return feature_vector.astype(np.float32)
    
    except Exception as e:
        logger.error(f"Feature extraction failed: {e}")
        logger.warning("Returning zero vector as fallback")
        return np.zeros(feature_dim, dtype=np.float32)


def extract_visual_features_from_bytes(image_bytes: bytes, feature_dim: int = 512) -> np.ndarray:
    """
    Extract visual features from image bytes.
    
    Args:
        image_bytes: Image data as bytes
        feature_dim: Target dimension for feature vector
        
    Returns:
        np.ndarray of shape (feature_dim,) - normalized feature vector
    """
    try:
        image = Image.open(io.BytesIO(image_bytes))
        return extract_visual_features(image, feature_dim)
    except Exception as e:
        logger.error(f"Failed to load image from bytes: {e}")
        return np.zeros(feature_dim, dtype=np.float32)


def extract_region_features(
    image: Image.Image, 
    bbox: tuple[int, int, int, int],
    feature_dim: int = 512
) -> np.ndarray:
    """
    Extract visual features from a specific region (bounding box) of the image.
    
    Args:
        image: PIL Image
        bbox: Bounding box as (x1, y1, x2, y2)
        feature_dim: Target dimension for feature vector
        
    Returns:
        np.ndarray of shape (feature_dim,) - normalized feature vector
    """
    try:
        x1, y1, x2, y2 = bbox
        # Crop to region of interest
        roi = image.crop((x1, y1, x2, y2))
        return extract_visual_features(roi, feature_dim)
    except Exception as e:
        logger.error(f"Region feature extraction failed: {e}")
        return np.zeros(feature_dim, dtype=np.float32)


def batch_extract_features(images: list[Image.Image], feature_dim: int = 512) -> np.ndarray:
    """
    Extract features from multiple images in batch.
    
    Args:
        images: List of PIL Images
        feature_dim: Target dimension for feature vector
        
    Returns:
        np.ndarray of shape (len(images), feature_dim)
    """
    features = []
    for img in images:
        feat = extract_visual_features(img, feature_dim)
        features.append(feat)
    
    return np.vstack(features)
