"""
backend/app/api/routes.py
─────────────────────────
FastAPI REST endpoints.

POST /analyze      → full pipeline (image + optional query)
POST /resume       → resume after clarification answer
GET  /health       → liveness check
"""

from __future__ import annotations

import json
from io import BytesIO
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from loguru import logger
from PIL import Image

from app.agents.graph import run_graph, resume_graph
from app.agents.state import AgentState

router = APIRouter(prefix="/api/v1", tags=["defect-diagnostic"])


@router.get("/health")
async def health_check():
    """Liveness probe."""
    return {"status": "ok", "service": "Defect Diagnostic Engine"}


@router.post("/analyze")
async def analyze(
    image: UploadFile = File(..., description="Defect image (JPEG/PNG)"),
    query: str = Form(default="", description="Optional user query about the defect"),
):
    """
    Full pipeline: vision → RAG → agent → solution.

    Returns either:
    - A complete solution JSON, or
    - A clarification question if detection confidence is low.
    """
    try:
        image_bytes = await image.read()
        logger.info(f"Received image: {image.filename}, size={len(image_bytes)} bytes")

        initial_state: AgentState = {
            "image_bytes": image_bytes,
            "user_query": query or "What is the defect and how do I fix it?",
            "clarification_rounds": 0,
        }

        result = run_graph(initial_state)

        # Return state without raw bytes (not JSON-serialisable)
        return _serialise_state(result)

    except Exception as exc:
        logger.exception("Pipeline error")
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/resume")
async def resume(payload: dict):
    """
    Resume pipeline after the user answered a clarification question.

    Body:
    {
      "state": { … previous state … },
      "clarification_answer": "The defect occurs every 3 hours …"
    }
    """
    try:
        state: AgentState = payload.get("state", {})
        answer: str = payload.get("clarification_answer", "")

        if not answer:
            raise HTTPException(status_code=400, detail="clarification_answer is required.")

        result = resume_graph(state, answer)
        return _serialise_state(result)

    except Exception as exc:
        logger.exception("Resume error")
        raise HTTPException(status_code=500, detail=str(exc))


# ── Helpers ───────────────────────────────────────────────────────────────────

def _serialise_state(state: dict) -> dict:
    """Convert byte fields to base64 strings for JSON serialization."""
    import base64
    
    safe = {}
    for k, v in state.items():
        if isinstance(v, (bytes, bytearray)):
            # Convert bytes to base64 string for JSON serialization
            safe[k] = base64.b64encode(v).decode('utf-8')
        else:
            safe[k] = v
    
    return safe
