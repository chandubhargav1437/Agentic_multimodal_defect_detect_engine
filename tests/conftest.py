"""
tests/conftest.py
──────────────────
Shared pytest fixtures for unit and integration tests.
"""

import sys
from pathlib import Path

import pytest
from PIL import Image

# Make backend importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))


@pytest.fixture
def sample_image() -> Image.Image:
    """A small blank test image (200×200 grey)."""
    return Image.new("RGB", (200, 200), color=(180, 180, 180))


@pytest.fixture
def sample_image_bytes(sample_image) -> bytes:
    import io
    buf = io.BytesIO()
    sample_image.save(buf, format="PNG")
    return buf.getvalue()
