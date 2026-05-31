"""
Verify that green pixels exist in the output images.
"""

import numpy as np
from PIL import Image
from pathlib import Path

def check_green_pixels(image_path):
    """Check if an image has green pixels (bounding boxes)."""
    if not Path(image_path).exists():
        return None, "File not found"
    
    img = Image.open(image_path)
    img_array = np.array(img.convert("RGB"))
    
    # Check for pure green pixels (0, 255, 0)
    green_mask = (img_array[:, :, 0] == 0) & (img_array[:, :, 1] == 255) & (img_array[:, :, 2] == 0)
    green_count = np.sum(green_mask)
    
    # Check for near-green pixels (allowing some JPEG compression artifacts)
    near_green_mask = (img_array[:, :, 0] < 10) & (img_array[:, :, 1] > 245) & (img_array[:, :, 2] < 10)
    near_green_count = np.sum(near_green_mask)
    
    return green_count, near_green_count

print("=" * 80)
print("VERIFYING GREEN PIXELS IN OUTPUT IMAGES")
print("=" * 80)

files_to_check = [
    "test_wafer_defect.jpg",
    "test_simple_green_boxes.jpg",
    "test_detector_debug_output.jpg",
    "test_output_with_green_boxes.jpg",
    "test_pipeline_output_with_boxes.jpg",
]

print("\nChecking for green pixels (RGB 0,255,0):\n")

for filename in files_to_check:
    green_count, near_green_count = check_green_pixels(filename)
    
    if green_count is None:
        print(f"❌ {filename}")
        print(f"   {near_green_count}")
    else:
        status = "✅" if green_count > 0 or near_green_count > 0 else "❌"
        print(f"{status} {filename}")
        print(f"   Pure green pixels: {green_count:,}")
        print(f"   Near-green pixels: {near_green_count:,}")
        
        if green_count > 0 or near_green_count > 0:
            print(f"   → GREEN BOXES PRESENT!")
        else:
            print(f"   → No green boxes found")
    print()

print("=" * 80)
print("\nINTERPRETATION:")
print("  - test_wafer_defect.jpg should have 0 green pixels (original)")
print("  - All other files should have green pixels (boxes drawn)")
print("  - If near-green > 0 but pure green = 0, JPEG compression affected color")
print("=" * 80)
