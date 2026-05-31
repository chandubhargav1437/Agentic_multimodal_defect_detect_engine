"""
Test script to verify green box detection is working
"""
import sys
from pathlib import Path

# Add backend to path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))

from PIL import Image
from app.vision.detector import detect_defects

# Load test image
test_image_path = "test_wafer_defect.jpg"
print(f"Loading test image: {test_image_path}")
image = Image.open(test_image_path)
print(f"Image size: {image.size}")

# Run detection
print("\nRunning detection...")
result = detect_defects(image)

print(f"\nDetection Results:")
print(f"  Defects found: {len(result.detections)}")
print(f"  Has defect: {result.has_defect}")

if result.detections:
    for i, det in enumerate(result.detections[:5]):  # Show first 5
        print(f"  #{i+1}: {det.label} (confidence: {det.confidence:.2%}) at ({det.x1},{det.y1})-({det.x2},{det.y2})")

# Save annotated image
if result.annotated_image:
    output_path = "test_output_with_green_boxes.jpg"
    result.annotated_image.save(output_path)
    print(f"\n✓ Annotated image saved to: {output_path}")
    print(f"  Image size: {result.annotated_image.size}")
    print(f"  Image mode: {result.annotated_image.mode}")
    print("\nOpen this file to verify green boxes are visible!")
else:
    print("\n❌ No annotated image created!")
