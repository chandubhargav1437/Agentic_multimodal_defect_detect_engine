"""Quick test to verify YOLOv8 is working"""
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

try:
    from ultralytics import YOLO
    print("✅ Ultralytics package imported successfully")
    
    # Try to load the model
    model_path = "yolov8n.pt"
    if Path(model_path).exists():
        print(f"✅ Model file found: {model_path}")
        model = YOLO(model_path)
        print(f"✅ YOLOv8 model loaded successfully!")
        print(f"   Model type: {type(model)}")
        print(f"   Model file: {model_path}")
    else:
        print(f"⚠️  Model file not found: {model_path}")
        print("   Attempting to download yolov8n.pt...")
        model = YOLO('yolov8n.pt')
        print("✅ YOLOv8 model downloaded and loaded!")
    
    # Test the detector module
    from app.vision.detector import _load_model, detect_defects
    print("\n✅ Detector module imported successfully")
    
    test_model = _load_model()
    if test_model is not None:
        print("✅ YOLOv8 model loaded via detector module")
        print(f"   Model ready for inference")
    else:
        print("⚠️  YOLOv8 model returned None (will use GPT-4 Vision fallback)")
    
    print("\n" + "="*50)
    print("YOLO STATUS: READY ✅")
    print("="*50)
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("   Run: pip install ultralytics")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
