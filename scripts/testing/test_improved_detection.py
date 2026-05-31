"""
Test script to verify improved defect detection
Compares detection sensitivity before and after improvements
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from PIL import Image
from app.vision.detector import detect_defects
from loguru import logger

def test_detection(image_path: str):
    """Test detection on a wafer image"""
    logger.info(f"Testing detection on: {image_path}")
    
    try:
        # Load image
        image = Image.open(image_path)
        logger.info(f"Image size: {image.size}")
        
        # Run detection
        result = detect_defects(image)
        
        # Print results
        logger.success(f"✅ Detected {len(result.detections)} defects")
        
        # Group by type
        defect_counts = {}
        for det in result.detections:
            defect_counts[det.label] = defect_counts.get(det.label, 0) + 1
        
        print("\n" + "="*60)
        print("DETECTION RESULTS")
        print("="*60)
        print(f"Total Defects: {len(result.detections)}")
        print("\nBreakdown by Type:")
        for defect_type, count in sorted(defect_counts.items()):
            print(f"  - {defect_type.upper()}: {count}")
        
        print("\nTop 5 Detections (by confidence):")
        for i, det in enumerate(result.detections[:5], 1):
            print(f"  {i}. {det.label} - confidence: {det.confidence:.2f} - area: {det.area}px²")
        
        print("="*60)
        
        # Save annotated image
        if result.annotated_image:
            output_path = Path(image_path).parent / f"{Path(image_path).stem}_detected.png"
            result.annotated_image.save(output_path)
            logger.success(f"Saved annotated image to: {output_path}")
        
        return result
        
    except Exception as e:
        logger.error(f"Detection failed: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Test with sample image
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        # Look for test images in data directory
        test_images = list(Path("data").rglob("*.jpg")) + list(Path("data").rglob("*.png"))
        if test_images:
            image_path = str(test_images[0])
            logger.info(f"No image specified, using: {image_path}")
        else:
            logger.error("No test image found. Usage: python test_improved_detection.py <image_path>")
            sys.exit(1)
    
    result = test_detection(image_path)
    
    if result:
        print("\n✅ Detection test completed successfully!")
        print(f"📊 Detection rate: {len(result.detections)} defects found")
        print("\n💡 TIP: Compare this with previous detection results to see improvement")
    else:
        print("\n❌ Detection test failed")
        sys.exit(1)
