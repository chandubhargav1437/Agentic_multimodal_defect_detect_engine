"""
Debug the detector to see exactly what's happening with box drawing.
"""

import sys
from pathlib import Path
from PIL import Image
import cv2
import numpy as np

# Add backend to path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))

from app.vision.detector import detect_defects

print("=" * 80)
print("DEBUGGING DETECTOR - GREEN BOXES")
print("=" * 80)

# Load test image
test_image_path = ROOT / "test_wafer_defect.jpg"
print(f"\n1. Loading image: {test_image_path}")
image = Image.open(test_image_path)
print(f"   Image size: {image.size}")
print(f"   Image mode: {image.mode}")

# Run detection
print("\n2. Running detect_defects()...")
result = detect_defects(image)

print(f"\n3. Detection results:")
print(f"   Has defect: {result.has_defect}")
print(f"   Number of detections: {len(result.detections)}")
print(f"   Annotated image exists: {result.annotated_image is not None}")

if result.annotated_image:
    print(f"   Annotated image size: {result.annotated_image.size}")
    print(f"   Annotated image mode: {result.annotated_image.mode}")
    
    # Save the annotated image
    output_path = ROOT / "test_detector_debug_output.jpg"
    result.annotated_image.save(output_path, quality=95)
    print(f"\n4. Saved annotated image to: {output_path}")
    
    # Check if the image actually changed
    original_array = np.array(image.convert("RGB"))
    annotated_array = np.array(result.annotated_image.convert("RGB"))
    
    difference = np.sum(np.abs(original_array.astype(int) - annotated_array.astype(int)))
    print(f"\n5. Image difference check:")
    print(f"   Total pixel difference: {difference}")
    
    if difference == 0:
        print("   ⚠️ WARNING: Annotated image is IDENTICAL to original!")
        print("   ⚠️ This means boxes were NOT drawn!")
    else:
        print("   ✅ Images are different - boxes were drawn!")
    
    # Check for green pixels
    green_mask = (annotated_array[:, :, 0] == 0) & (annotated_array[:, :, 1] == 255) & (annotated_array[:, :, 2] == 0)
    green_pixel_count = np.sum(green_mask)
    print(f"\n6. Green pixel check:")
    print(f"   Pure green pixels (0,255,0): {green_pixel_count}")
    
    if green_pixel_count == 0:
        print("   ⚠️ WARNING: NO green pixels found!")
        print("   ⚠️ Boxes were not drawn in green!")
    else:
        print("   ✅ Green pixels found - boxes are green!")
else:
    print("\n   ❌ ERROR: No annotated image returned!")

# Show first few detections
if result.detections:
    print(f"\n7. First 5 detections:")
    for i, det in enumerate(result.detections[:5]):
        print(f"   {i+1}. {det.label} @ ({det.x1},{det.y1})-({det.x2},{det.y2}) conf={det.confidence:.2%}")

print("\n" + "=" * 80)
print("OPEN: test_detector_debug_output.jpg")
print("CHECK: Do you see green boxes?")
print("=" * 80)
