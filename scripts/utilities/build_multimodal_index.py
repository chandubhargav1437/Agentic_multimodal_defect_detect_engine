"""
build_multimodal_index.py
──────────────────────────
Standalone script to build multimodal FAISS index.

This creates a multimodal index combining:
- Visual features from YOLOv8 (wafer defect appearance)
- Text features from BGE-M3 (defect descriptions)

Run this script after:
1. Initial setup
2. Adding new knowledge base entries
3. Updating defect images

Usage:
    python build_multimodal_index.py
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.rag.ingest_multimodal import main

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚀 BUILDING MULTIMODAL FAISS INDEX")
    print("="*70)
    print("\nThis will create a multimodal index combining:")
    print("  • Visual features from YOLOv8 (512-dim)")
    print("  • Text features from BGE-M3 (1024-dim)")
    print("  • Total embedding dimension: 1536-dim")
    print("\n" + "="*70 + "\n")
    
    try:
        main()
        
        print("\n" + "="*70)
        print("✅ SUCCESS! Multimodal index is ready.")
        print("="*70)
        print("\nYou can now use multimodal retrieval in your application:")
        print("  • Image-only queries: Find visually similar defects")
        print("  • Text-only queries: Search by description")
        print("  • Hybrid queries: Combine image + text (best performance)")
        print("\n" + "="*70 + "\n")
        
    except Exception as e:
        print("\n" + "="*70)
        print(f"❌ ERROR: {e}")
        print("="*70)
        print("\nTroubleshooting:")
        print("  1. Ensure knowledge base exists: data/knowledge_base/defect_knowledge.json")
        print("  2. Check YOLOv8 model is available: data/models/yolov8n.pt")
        print("  3. Verify BGE-M3 model can be downloaded")
        print("  4. Check disk space for FAISS index")
        print("\n" + "="*70 + "\n")
        sys.exit(1)
