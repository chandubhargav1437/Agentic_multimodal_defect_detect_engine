"""
backend/app/utils/image_utils.py
─────────────────────────────────
Helpers for pre-processing and quality validation of input images.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Tuple

import numpy as np
from loguru import logger
from PIL import Image


# ── Constants ─────────────────────────────────────────────────────────────────
MIN_WIDTH = 64
MIN_HEIGHT = 64
MAX_DIMENSION = 1280          # Resize longest edge to this (keeps aspect ratio)
BLUR_THRESHOLD = 100.0        # Laplacian variance below this → blurry


# ── Public helpers ────────────────────────────────────────────────────────────

def load_image(source) -> Image.Image:
    """
    Load a PIL Image from a file path, bytes, or an existing PIL Image.

    Args:
        source: str | Path | bytes | BytesIO | PIL.Image

    Returns:
        PIL.Image in RGB mode.
    """
    if isinstance(source, Image.Image):
        return source.convert("RGB")
    if isinstance(source, (bytes, bytearray)):
        source = io.BytesIO(source)
    return Image.open(source).convert("RGB")


def validate_image(image: Image.Image) -> Tuple[bool, str]:
    """
    Basic quality checks on an image.

    Returns:
        (is_valid: bool, message: str)
    """
    w, h = image.size

    if w < MIN_WIDTH or h < MIN_HEIGHT:
        return False, f"Image too small ({w}×{h}). Minimum is {MIN_WIDTH}×{MIN_HEIGHT}."

    # Check for blurriness using Laplacian variance on grayscale
    gray = np.array(image.convert("L"), dtype=np.float32)
    # Simple Laplacian kernel approximation
    if gray.shape[0] > 2 and gray.shape[1] > 2:
        laplacian = (
            gray[2:, 1:-1] + gray[:-2, 1:-1] +
            gray[1:-1, 2:] + gray[1:-1, :-2] -
            4 * gray[1:-1, 1:-1]
        )
        laplacian_var = float(np.var(laplacian))
    else:
        laplacian_var = BLUR_THRESHOLD + 1  # Skip check for tiny images
    
    if laplacian_var < BLUR_THRESHOLD:
        logger.warning(f"Image may be blurry (Laplacian var={laplacian_var:.1f})")
        return False, (
            f"Image appears blurry (sharpness score: {laplacian_var:.1f}). "
            "Please upload a clearer photo for best results."
        )

    return True, "OK"


def resize_for_inference(image: Image.Image) -> Image.Image:
    """
    Resize image so the longest dimension ≤ MAX_DIMENSION, preserving aspect ratio.
    Returns original if already within limits.
    """
    w, h = image.size
    longest = max(w, h)
    if longest <= MAX_DIMENSION:
        return image

    scale = MAX_DIMENSION / longest
    new_w, new_h = int(w * scale), int(h * scale)
    logger.debug(f"Resizing image from {w}×{h} → {new_w}×{new_h}")
    return image.resize((new_w, new_h), Image.LANCZOS)


def image_to_bytes(image: Image.Image, fmt: str = "PNG") -> bytes:
    """Serialize a PIL Image to raw bytes."""
    buf = io.BytesIO()
    image.save(buf, format=fmt)
    return buf.getvalue()
