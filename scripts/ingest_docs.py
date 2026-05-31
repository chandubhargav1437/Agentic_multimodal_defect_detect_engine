"""
scripts/ingest_docs.py
───────────────────────
One-time script to build the FAISS knowledge-base index.

Usage (from project root):
  python scripts/ingest_docs.py

Must be run before launching the API or Gradio UI.
"""

import sys
from pathlib import Path

# Make sure the backend package is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.rag.ingest import run_ingestion
from loguru import logger

if __name__ == "__main__":
    logger.info("Starting knowledge-base ingestion …")
    run_ingestion()
    logger.success("Ingestion complete. You can now run the application.")
