"""
test_multimodal_retrieval.py
─────────────────────────────
Test script for multimodal retrieval functionality.

Tests:
1. Visual feature extraction from YOLOv8
2. Text feature extraction from BGE-M3
3. Multimodal embedding fusion
4. Multimodal FAISS retrieval
5. Comparison with text-only retrieval
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from PIL import Image
import numpy as np
from loguru import logger

from app.vision.feature_extractor import extract_visual_features
from app.rag.embedder import embed_texts
from app.rag.multimodal_embedder import embed_multimodal, get_multimodal_embedder
from app.rag.multimodal_retriever import (
    retrieve_multimodal,
    retrieve_by_image,
    retrieve_by_text,
    retrieve_hybrid,
    check_multimodal_index_exists,
    get_multimodal_index_stats
)


def test_visual_features():
    """Test YOLOv8 visual feature extraction."""
    print("\n" + "="*70)
    print("TEST 1: Visual Feature Extraction (YOLOv8)")
    print("="*70)
    
    # Try to load a test image
    test_images = [
        "test_wafer_new.jpg",
        "test_wafer.jpg",
        "data/test_images/wafer.jpg"
    ]
    
    test_image = None
    for img_path in test_images:
        if Path(img_path).exists():
            test_image = img_path
            break
    
    if test_image is None:
        print("⚠️  No test image found. Skipping visual feature test.")
        return False
    
    try:
        image = Image.open(test_image)
        print(f"✓ Loaded test image: {test_image}")
        print(f"  Image size: {image.size}")
        
        features = extract_visual_features(image, feature_dim=512)
        print(f"✓ Extracted visual features")
        print(f"  Feature shape: {features.shape}")
        print(f"  Feature norm: {np.linalg.norm(features):.3f}")
        print(f"  Feature range: [{features.min():.3f}, {features.max():.3f}]")
        
        # Check if features are non-zero
        if np.allclose(features, 0):
            print("⚠️  Warning: Features are all zeros (YOLOv8 may not be loaded)")
            return False
        
        print("✅ Visual feature extraction working!")
        return True
        
    except Exception as e:
        print(f"❌ Visual feature extraction failed: {e}")
        return False


def test_text_features():
    """Test BGE-M3 text feature extraction."""
    print("\n" + "="*70)
    print("TEST 2: Text Feature Extraction (BGE-M3)")
    print("="*70)
    
    try:
        test_text = "particle defect on wafer surface"
        print(f"✓ Test text: '{test_text}'")
        
        features = embed_texts([test_text], use_cache=False)[0]
        print(f"✓ Extracted text features")
        print(f"  Feature shape: {features.shape}")
        print(f"  Feature norm: {np.linalg.norm(features):.3f}")
        print(f"  Feature range: [{features.min():.3f}, {features.max():.3f}]")
        
        print("✅ Text feature extraction working!")
        return True
        
    except Exception as e:
        print(f"❌ Text feature extraction failed: {e}")
        return False


def test_multimodal_fusion():
    """Test multimodal embedding fusion."""
    print("\n" + "="*70)
    print("TEST 3: Multimodal Embedding Fusion")
    print("="*70)
    
    try:
        embedder = get_multimodal_embedder()
        print(f"✓ Multimodal embedder initialized")
        print(f"  Visual dim: {embedder.visual_dim}")
        print(f"  Text dim: {embedder.text_dim}")
        print(f"  Fusion method: {embedder.fusion_method}")
        print(f"  Output dim: {embedder.get_embedding_dim()}")
        
        # Test text-only
        text_only = embed_multimodal(text="scratch defect")
        print(f"\n✓ Text-only embedding: shape={text_only.shape}")
        
        # Test image-only (if available)
        test_images = ["test_wafer_new.jpg", "test_wafer.jpg"]
        test_image = None
        for img_path in test_images:
            if Path(img_path).exists():
                test_image = img_path
                break
        
        if test_image:
            image = Image.open(test_image)
            image_only = embed_multimodal(image=image)
            print(f"✓ Image-only embedding: shape={image_only.shape}")
            
            # Test hybrid
            hybrid = embed_multimodal(image=image, text="scratch defect")
            print(f"✓ Hybrid embedding: shape={hybrid.shape}")
            
            # Check they're different
            if not np.allclose(text_only, hybrid):
                print("✓ Embeddings are different (as expected)")
            else:
                print("⚠️  Warning: Embeddings are identical")
        
        print("✅ Multimodal fusion working!")
        return True
        
    except Exception as e:
        print(f"❌ Multimodal fusion failed: {e}")
        return False


def test_multimodal_index():
    """Test multimodal FAISS index."""
    print("\n" + "="*70)
    print("TEST 4: Multimodal FAISS Index")
    print("="*70)
    
    # Check if index exists
    exists = check_multimodal_index_exists()
    print(f"Index exists: {exists}")
    
    if not exists:
        print("\n⚠️  Multimodal index not found!")
        print("Run: python build_multimodal_index.py")
        return False
    
    # Get stats
    stats = get_multimodal_index_stats()
    print(f"\n✓ Index statistics:")
    print(f"  Vectors: {stats['num_vectors']}")
    print(f"  Chunks: {stats['num_chunks']}")
    print(f"  Embedding dim: {stats['embedding_dim']}")
    print(f"  Visual dim: {stats['visual_dim']}")
    print(f"  Text dim: {stats['text_dim']}")
    print(f"  Fusion: {stats['fusion_method']}")
    
    print("✅ Multimodal index loaded!")
    return True


def test_retrieval():
    """Test multimodal retrieval."""
    print("\n" + "="*70)
    print("TEST 5: Multimodal Retrieval")
    print("="*70)
    
    if not check_multimodal_index_exists():
        print("⚠️  Multimodal index not found. Skipping retrieval test.")
        return False
    
    try:
        # Test 1: Text-only retrieval
        print("\n--- Text-only retrieval ---")
        results = retrieve_by_text("scratch defect", top_k=3)
        print(f"✓ Found {len(results)} results")
        for i, doc in enumerate(results, 1):
            print(f"  {i}. {doc['title']} (score: {doc['score']:.3f})")
        
        # Test 2: Image-only retrieval (if image available)
        test_images = ["test_wafer_new.jpg", "test_wafer.jpg"]
        test_image = None
        for img_path in test_images:
            if Path(img_path).exists():
                test_image = img_path
                break
        
        if test_image:
            print("\n--- Image-only retrieval ---")
            image = Image.open(test_image)
            results = retrieve_by_image(image, top_k=3)
            print(f"✓ Found {len(results)} results")
            for i, doc in enumerate(results, 1):
                print(f"  {i}. {doc['title']} (score: {doc['score']:.3f})")
            
            # Test 3: Hybrid retrieval
            print("\n--- Hybrid retrieval (image + text) ---")
            results = retrieve_hybrid(image, "What causes this defect?", top_k=3)
            print(f"✓ Found {len(results)} results")
            for i, doc in enumerate(results, 1):
                print(f"  {i}. {doc['title']} (score: {doc['score']:.3f})")
        
        print("\n✅ Multimodal retrieval working!")
        return True
        
    except Exception as e:
        print(f"❌ Multimodal retrieval failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "="*70)
    print("🧪 MULTIMODAL RETRIEVAL TEST SUITE")
    print("="*70)
    
    results = {
        "Visual Features": test_visual_features(),
        "Text Features": test_text_features(),
        "Multimodal Fusion": test_multimodal_fusion(),
        "Multimodal Index": test_multimodal_index(),
        "Multimodal Retrieval": test_retrieval()
    }
    
    # Summary
    print("\n" + "="*70)
    print("📊 TEST SUMMARY")
    print("="*70)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}  {test_name}")
    
    total = len(results)
    passed = sum(results.values())
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Multimodal retrieval is ready.")
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
        if not results["Multimodal Index"]:
            print("\n💡 Tip: Run 'python build_multimodal_index.py' to create the index.")
    
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
