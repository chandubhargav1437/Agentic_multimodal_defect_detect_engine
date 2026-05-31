"""
Test CV Heuristics Detection
Verifies ultra-conservative thresholds work correctly
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from PIL import Image
import numpy as np
from app.vision.detector import _analyze_image_for_defects

def create_test_image(defect_type: str) -> Image.Image:
    """Create synthetic test images for different defect types"""
    img = np.ones((400, 400, 3), dtype=np.uint8) * 200  # Gray background
    
    if defect_type == "scratch":
        # Draw 5+ parallel lines (scratches)
        for i in range(6):
            y = 100 + i * 30
            img[y:y+3, 50:300] = [50, 50, 50]  # Dark lines
    
    elif defect_type == "corrosion":
        # Draw large rust-colored region (>10% of image)
        img[100:300, 100:300] = [180, 100, 60]  # Rust color (brown/orange)
    
    elif defect_type == "crack":
        # Draw thin elongated features
        img[150:350, 195:200] = [30, 30, 30]  # Vertical crack
        img[100:300, 245:250] = [30, 30, 30]  # Another crack
    
    elif defect_type == "normal":
        # Just gray background, no defects
        pass
    
    elif defect_type == "minor_marks":
        # Just 1-2 small marks (should NOT trigger detection)
        img[150:153, 100:150] = [50, 50, 50]  # One small line
    
    return Image.fromarray(img)


def test_detection():
    """Test CV heuristics with different image types"""
    
    print("=" * 60)
    print("TESTING ULTRA-CONSERVATIVE CV HEURISTICS")
    print("=" * 60)
    
    test_cases = [
        ("scratch", True, "Should detect obvious scratches"),
        ("corrosion", True, "Should detect obvious corrosion"),
        ("crack", True, "Should detect obvious cracks"),
        ("normal", False, "Should NOT detect on normal image"),
        ("minor_marks", False, "Should NOT detect minor marks"),
    ]
    
    results = []
    
    for defect_type, should_detect, description in test_cases:
        print(f"\n{'─' * 60}")
        print(f"Test: {defect_type.upper()}")
        print(f"Expected: {'DETECT' if should_detect else 'NO DETECTION (empty)'}")
        print(f"Description: {description}")
        print(f"{'─' * 60}")
        
        # Create test image
        img = create_test_image(defect_type)
        
        # Run detection
        result = _analyze_image_for_defects(img)
        
        # Check result
        detected = result.has_defect
        
        if detected:
            primary = result.primary_defect
            print(f"✅ DETECTED: {primary.label} (confidence: {primary.confidence:.1%})")
        else:
            print(f"❌ NO DETECTION (empty result)")
        
        # Verify expectation
        if detected == should_detect:
            print(f"✅ PASS - Behavior matches expectation")
            results.append(("PASS", defect_type))
        else:
            print(f"❌ FAIL - Expected {'detection' if should_detect else 'no detection'}")
            results.append(("FAIL", defect_type))
    
    # Summary
    print(f"\n{'=' * 60}")
    print("TEST SUMMARY")
    print(f"{'=' * 60}")
    
    passed = sum(1 for r in results if r[0] == "PASS")
    total = len(results)
    
    for status, test_name in results:
        icon = "✅" if status == "PASS" else "❌"
        print(f"{icon} {test_name}: {status}")
    
    print(f"\n{passed}/{total} tests passed ({passed/total*100:.0f}%)")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED - ULTRA-CONSERVATIVE DETECTION WORKING!")
    else:
        print("\n⚠️ SOME TESTS FAILED - Review detection thresholds")
    
    return passed == total


if __name__ == "__main__":
    success = test_detection()
    sys.exit(0 if success else 1)
