"""
Simple test to draw green boxes directly on the image.
This bypasses all the complex pipeline to verify drawing works.
"""

import cv2
import numpy as np
from PIL import Image

# Load the test image
print("Loading test image...")
img = Image.open("test_wafer_defect.jpg")
img_array = np.array(img.convert("RGB"))

print(f"Image loaded: {img_array.shape}")

# Draw some test green boxes
GREEN = (0, 255, 0)  # RGB format

print("Drawing test green boxes...")

# Draw 5 test boxes at different locations
test_boxes = [
    (100, 100, 300, 300),   # Top-left
    (700, 100, 900, 300),   # Top-right
    (100, 700, 300, 900),   # Bottom-left
    (700, 700, 900, 900),   # Bottom-right
    (400, 400, 600, 600),   # Center
]

for i, (x1, y1, x2, y2) in enumerate(test_boxes):
    # Draw thick green rectangle
    cv2.rectangle(img_array, (x1, y1), (x2, y2), GREEN, 10)
    
    # Draw label
    label = f"TEST BOX {i+1}"
    cv2.putText(img_array, label, (x1, y1 - 10),
               cv2.FONT_HERSHEY_SIMPLEX, 1.0, GREEN, 3)
    
    print(f"  Drew box {i+1}: ({x1}, {y1}) to ({x2}, {y2})")

# Add title
cv2.putText(img_array, "GREEN BOXES TEST", (50, 50),
           cv2.FONT_HERSHEY_SIMPLEX, 1.5, GREEN, 4)

# Convert back to PIL and save
result_image = Image.fromarray(img_array)
output_path = "test_simple_green_boxes.jpg"
result_image.save(output_path, quality=95)

print(f"\n✅ Saved to: {output_path}")
print(f"   Image size: {result_image.size}")
print(f"   Image mode: {result_image.mode}")
print("\n🔍 Open this file to verify green boxes are visible!")
print("   If you see 5 green boxes, the drawing code works.")
print("   If not, there's an issue with OpenCV or the image format.")
