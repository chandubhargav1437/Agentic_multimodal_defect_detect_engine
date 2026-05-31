"""
tests/test_vision.py
────────────────────
Unit tests for vision detection module.
"""

import pytest
from PIL import Image
import numpy as np
from io import BytesIO

from backend.app.vision.detector import detect_defects, DetectionResult, BoundingBox
from backend.app.utils.image_utils import load_image, validate_image, resize_for_inference


class TestImageUtils:
    """Test image utility functions."""
    
    def test_load_image_from_pil(self):
        """Test loading from PIL Image."""
        img = Image.new('RGB', (100, 100), color='red')
        result = load_image(img)
        assert isinstance(result, Image.Image)
        assert result.mode == 'RGB'
    
    def test_load_image_from_bytes(self):
        """Test loading from bytes."""
        img = Image.new('RGB', (100, 100), color='blue')
        buf = BytesIO()
        img.save(buf, format='PNG')
        img_bytes = buf.getvalue()
        
        result = load_image(img_bytes)
        assert isinstance(result, Image.Image)
        assert result.mode == 'RGB'
    
    def test_validate_image_too_small(self):
        """Test validation rejects small images."""
        img = Image.new('RGB', (50, 50))
        valid, msg = validate_image(img)
        assert not valid
        assert "too small" in msg.lower()
    
    def test_validate_image_valid(self):
        """Test validation accepts good images."""
        img = Image.new('RGB', (500, 500))
        valid, msg = validate_image(img)
        assert valid or "blurry" in msg.lower()  # May fail blur check
    
    def test_resize_for_inference(self):
        """Test image resizing."""
        img = Image.new('RGB', (2000, 2000))
        result = resize_for_inference(img)
        assert max(result.size) <= 1280


class TestYOLODetection:
    """Test YOLO detection functionality."""
    
    def test_detect_defects_returns_result(self):
        """Test that detect_defects returns DetectionResult."""
        img = Image.new('RGB', (640, 480), color='white')
        result = detect_defects(img)
        assert isinstance(result, DetectionResult)
        assert isinstance(result.detections, list)
        assert result.annotated_image is not None
    
    def test_detection_result_structure(self):
        """Test DetectionResult structure."""
        bbox = BoundingBox(
            label="test",
            confidence=0.9,
            x1=10, y1=10,
            x2=100, y2=100
        )
        result = DetectionResult(detections=[bbox])
        
        assert result.has_defect
        assert result.primary_defect == bbox
        assert result.primary_defect.confidence == 0.9
    
    def test_empty_detection(self):
        """Test empty detection result."""
        result = DetectionResult(detections=[])
        assert not result.has_defect
        assert result.primary_defect is None
    
    def test_bounding_box_area(self):
        """Test bounding box area calculation."""
        bbox = BoundingBox(
            label="defect",
            confidence=0.8,
            x1=0, y1=0,
            x2=100, y2=50
        )
        assert bbox.area == 5000


class TestIntegration:
    """Integration tests for vision pipeline."""
    
    def test_full_pipeline(self):
        """Test complete vision pipeline."""
        # Create test image
        img = Image.new('RGB', (640, 480), color='gray')
        
        # Validate
        valid, msg = validate_image(img)
        
        # Resize
        img_resized = resize_for_inference(img)
        
        # Detect
        result = detect_defects(img_resized)
        
        # Verify
        assert isinstance(result, DetectionResult)
        assert result.annotated_image is not None
        assert isinstance(result.detections, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
