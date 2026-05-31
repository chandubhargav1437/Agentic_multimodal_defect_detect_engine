"""
backend/app/agents/state.py
────────────────────────────
LangGraph agent state schema.
Uses TypedDict so LangGraph can validate and route on fields.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from typing_extensions import TypedDict


class AgentState(TypedDict, total=False):
    # ── Input ──────────────────────────────────────────────────────────────
    image_bytes: bytes                  # raw image uploaded by user
    user_query: str                     # original free-text query

    # ── Vision output ──────────────────────────────────────────────────────
    defect_label: str                   # primary YOLO class name
    defect_confidence: float            # [0, 1]
    all_detections: List[Dict]          # full detection list
    annotated_image_bytes: bytes        # image with bounding boxes drawn

    # ── RAG output ────────────────────────────────────────────────────────
    enhanced_query: str                 # query after enrichment by LLM
    retrieved_docs: List[Dict]          # chunks from FAISS
    context_text: str                   # formatted context for LLM

    # ── Reasoning ────────────────────────────────────────────────────────
    clarification_question: str         # question to ask the user (if needed)
    clarification_answer: str           # user's reply to clarification
    clarification_rounds: int           # counter to prevent infinite loops

    # ── Final output ─────────────────────────────────────────────────────
    solution: Dict[str, Any]            # structured JSON solution

    # ── Control ──────────────────────────────────────────────────────────
    error: str                          # error message if pipeline fails
    next_action: str                    # routing hint used by decision node
