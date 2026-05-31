"""
Test the full pipeline to verify green boxes are working end-to-end.
This simulates what the frontend does.
"""

import sys
from pathlib import Path
from io import BytesIO
from PIL import Image

# Add backend to path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))

from app.agents.graph import run_graph
from app.agents.state import AgentState
from app.utils.image_utils import image_to_bytes, load_image

def test_pipeline():
    print("=" * 80)
    print("TESTING FULL PIPELINE WITH GREEN BOXES")
    print("=" * 80)
    
    # Load test image
    test_image_path = ROOT / "test_wafer_defect.jpg"
    if not test_image_path.exists():
        print(f"❌ Test image not found: {test_image_path}")
        return
    
    print(f"\n✓ Loading test image: {test_image_path}")
    with open(test_image_path, "rb") as f:
        image_bytes = f.read()
    
    print(f"✓ Image size: {len(image_bytes)} bytes")
    
    # Create initial state
    initial_state: AgentState = {
        "image_bytes": image_bytes,
        "user_query": "What defects are present and how do I fix them?",
        "clarification_rounds": 0,
    }
    
    print("\n🚀 Running full pipeline...")
    result = run_graph(initial_state)
    
    print("\n" + "=" * 80)
    print("PIPELINE RESULTS")
    print("=" * 80)
    
    # Check what we got back
    print(f"\n📊 Result keys: {list(result.keys())}")
    
    # Check for annotated image
    ann_bytes = result.get("annotated_image_bytes")
    if ann_bytes:
        print(f"\n✅ annotated_image_bytes found!")
        print(f"   Type: {type(ann_bytes)}")
        print(f"   Size: {len(ann_bytes)} bytes")
        
        # Try to load and save it
        try:
            ann_image = Image.open(BytesIO(ann_bytes))
            print(f"   Image size: {ann_image.size}")
            print(f"   Image mode: {ann_image.mode}")
            
            # Save it
            output_path = ROOT / "test_pipeline_output_with_boxes.jpg"
            ann_image.save(output_path)
            print(f"\n💾 Saved annotated image to: {output_path}")
            print(f"   ✓ Open this file to verify green boxes are present!")
            
        except Exception as e:
            print(f"\n❌ Failed to load annotated image: {e}")
    else:
        print(f"\n❌ No annotated_image_bytes in result!")
    
    # Check defect info
    defect_label = result.get("defect_label", "unknown")
    defect_conf = result.get("defect_confidence", 0.0)
    all_detections = result.get("all_detections", [])
    
    print(f"\n🎯 Defect Detection:")
    print(f"   Label: {defect_label}")
    print(f"   Confidence: {defect_conf:.2%}")
    print(f"   Total detections: {len(all_detections)}")
    
    # Check solution
    solution = result.get("solution", {})
    if solution:
        print(f"\n📋 Solution generated:")
        print(f"   Keys: {list(solution.keys())}")
    
    # Check clarification
    clarification = result.get("clarification_question", "")
    if clarification:
        print(f"\n❓ Clarification requested: {clarification}")
    
    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)
    print("\n✓ Check test_pipeline_output_with_boxes.jpg for green boxes!")
    print("✓ If green boxes are visible, the pipeline is working correctly.")
    print("✓ The issue is in the frontend display or browser caching.")
    print("\n")

if __name__ == "__main__":
    test_pipeline()
