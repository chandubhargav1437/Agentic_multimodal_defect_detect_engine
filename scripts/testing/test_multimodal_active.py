"""
Test script to verify multimodal retrieval is active and being used.
"""

from pathlib import Path
from PIL import Image
import io
from loguru import logger

# Test 1: Check if multimodal index exists
def test_index_exists():
    """Test if multimodal index files exist."""
    logger.info("Test 1: Checking if multimodal index exists...")
    
    index_path = Path("data/faiss_index/multimodal/index.faiss")
    metadata_path = Path("data/faiss_index/multimodal/metadata.pkl")
    
    if index_path.exists() and metadata_path.exists():
        logger.success("✅ Multimodal index files exist!")
        logger.info(f"  - Index: {index_path}")
        logger.info(f"  - Metadata: {metadata_path}")
        return True
    else:
        logger.error("❌ Multimodal index files NOT found")
        return False

# Test 2: Check if multimodal retriever can load the index
def test_retriever_loads():
    """Test if multimodal retriever can load the index."""
    logger.info("\nTest 2: Testing multimodal retriever loading...")
    
    try:
        from backend.app.rag.multimodal_retriever import check_multimodal_index_exists
        
        exists = check_multimodal_index_exists()
        if exists:
            logger.success("✅ Multimodal retriever confirms index exists!")
            return True
        else:
            logger.error("❌ Multimodal retriever says index doesn't exist")
            return False
    except Exception as e:
        logger.error(f"❌ Error loading multimodal retriever: {e}")
        return False

# Test 3: Test retrieval with dummy image
def test_multimodal_retrieval():
    """Test actual multimodal retrieval."""
    logger.info("\nTest 3: Testing multimodal retrieval with dummy image...")
    
    try:
        from backend.app.rag.multimodal_retriever import retrieve_multimodal
        
        # Create a dummy image (100x100 black image)
        dummy_image = Image.new('RGB', (100, 100), color='black')
        img_bytes = io.BytesIO()
        dummy_image.save(img_bytes, format='PNG')
        img_bytes = img_bytes.getvalue()
        
        # Try multimodal retrieval
        docs = retrieve_multimodal(
            image_bytes=img_bytes,
            text="scratch defect",
            top_k=3
        )
        
        if docs:
            logger.success(f"✅ Multimodal retrieval returned {len(docs)} documents!")
            for i, doc in enumerate(docs):
                logger.info(f"  Doc {i+1}: {doc.get('defect_type', 'unknown')} (score: {doc.get('score', 0):.4f})")
            return True
        else:
            logger.warning("⚠️  Multimodal retrieval returned no documents")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error during multimodal retrieval: {e}")
        import traceback
        traceback.print_exc()
        return False

# Test 4: Test nodes.py integration
def test_nodes_integration():
    """Test if nodes.py will use multimodal retrieval."""
    logger.info("\nTest 4: Testing nodes.py integration...")
    
    try:
        from backend.app.agents.nodes import retriever_node
        from backend.app.agents.state import AgentState
        
        # Create dummy state
        dummy_image = Image.new('RGB', (100, 100), color='black')
        img_bytes = io.BytesIO()
        dummy_image.save(img_bytes, format='PNG')
        img_bytes = img_bytes.getvalue()
        
        state = {
            "image_bytes": img_bytes,
            "enhanced_query": "scratch defect on wafer surface",
            "user_query": "what is this defect?",
            "defect_label": "scratch"
        }
        
        # Call retriever node
        result = retriever_node(state)
        
        if result.get("retrieved_docs"):
            logger.success(f"✅ Retriever node returned {len(result['retrieved_docs'])} documents!")
            logger.info("  This confirms multimodal retrieval is integrated and working!")
            return True
        else:
            logger.warning("⚠️  Retriever node returned no documents")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error testing nodes integration: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    logger.info("="*70)
    logger.info("MULTIMODAL RETRIEVAL ACTIVATION TEST")
    logger.info("="*70)
    
    results = []
    
    # Run tests
    results.append(("Index Exists", test_index_exists()))
    results.append(("Retriever Loads", test_retriever_loads()))
    results.append(("Multimodal Retrieval", test_multimodal_retrieval()))
    results.append(("Nodes Integration", test_nodes_integration()))
    
    # Summary
    logger.info("\n" + "="*70)
    logger.info("TEST SUMMARY")
    logger.info("="*70)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{test_name:.<50} {status}")
    
    all_passed = all(result[1] for result in results)
    
    logger.info("="*70)
    if all_passed:
        logger.success("""
╔══════════════════════════════════════════════════════════════╗
║  🎉 ALL TESTS PASSED!                                        ║
║  Multimodal retrieval is ACTIVE and working!                 ║
╚══════════════════════════════════════════════════════════════╝
        """)
    else:
        logger.error("""
╔══════════════════════════════════════════════════════════════╗
║  ⚠️  SOME TESTS FAILED                                       ║
║  Check the logs above for details                            ║
╚══════════════════════════════════════════════════════════════╝
        """)
    
    return all_passed

if __name__ == "__main__":
    main()
