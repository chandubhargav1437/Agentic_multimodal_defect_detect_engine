"""
scripts/verify_setup.py
────────────────────────
Verify that the system is properly configured and ready to run.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from loguru import logger


def check_env_file():
    """Check if .env file exists and has API key."""
    env_file = Path(__file__).parent.parent / ".env"
    if not env_file.exists():
        logger.error("❌ .env file not found!")
        logger.info("Run: copy .env.example .env")
        return False
    
    content = env_file.read_text()
    if "your-openai-key-here" in content or "your-anthropic-key-here" in content:
        logger.warning("⚠️  .env file exists but API key not set")
        logger.info("Edit .env and add your API key")
        logger.info("Get OpenAI key: https://platform.openai.com/api-keys")
        return False
    
    logger.success("✅ .env file configured")
    return True


def check_dependencies():
    """Check if all required packages are installed."""
    try:
        import ultralytics
        import sentence_transformers
        import faiss
        import langgraph
        import gradio
        import fastapi
        logger.success("✅ All dependencies installed")
        return True
    except ImportError as e:
        logger.error(f"❌ Missing dependency: {e}")
        logger.info("Run: pip install -r requirements.txt")
        return False


def check_faiss_index():
    """Check if FAISS index has been built."""
    index_file = Path(__file__).parent.parent / "data" / "faiss_index" / "index.faiss"
    if not index_file.exists():
        logger.warning("⚠️  FAISS index not built")
        logger.info("Run: python scripts\\ingest_docs.py")
        return False
    
    logger.success("✅ FAISS index exists")
    return True


def check_knowledge_base():
    """Check if knowledge base exists."""
    kb_file = Path(__file__).parent.parent / "data" / "knowledge_base" / "defect_knowledge.json"
    if not kb_file.exists():
        logger.error("❌ Knowledge base not found!")
        return False
    
    logger.success("✅ Knowledge base exists")
    return True


def main():
    """Run all checks."""
    logger.info("🔍 Verifying system setup...\n")
    
    checks = [
        ("Environment Configuration", check_env_file),
        ("Dependencies", check_dependencies),
        ("Knowledge Base", check_knowledge_base),
        ("FAISS Index", check_faiss_index),
    ]
    
    results = []
    for name, check_func in checks:
        logger.info(f"Checking: {name}")
        results.append(check_func())
        print()
    
    if all(results):
        logger.success("🎉 All checks passed! System is ready to run.")
        logger.info("\nTo start the application:")
        logger.info("  python frontend\\app.py")
        return 0
    else:
        logger.warning("⚠️  Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
