"""
tests/test_agent.py
────────────────────
Integration tests for individual LangGraph nodes (mocked LLM + YOLO).
"""

from unittest.mock import MagicMock, patch

import numpy as np
import pytest


class TestDecisionNode:
    def test_generates_when_confident(self):
        from app.agents.nodes import decision_node

        state = {
            "defect_confidence": 0.85,
            "retrieved_docs": [{"text": "doc1"}],
            "clarification_rounds": 0,
        }
        result = decision_node(state)
        assert result["next_action"] == "generate"

    def test_clarifies_when_low_confidence_and_no_docs(self):
        from app.agents.nodes import decision_node

        state = {
            "defect_confidence": 0.2,
            "retrieved_docs": [],
            "clarification_rounds": 0,
        }
        result = decision_node(state)
        assert result["next_action"] == "clarify"

    def test_generates_when_max_rounds_reached(self):
        from app.agents.nodes import decision_node
        from app.core.config import settings

        state = {
            "defect_confidence": 0.1,
            "retrieved_docs": [],
            "clarification_rounds": settings.max_clarification_rounds,
        }
        result = decision_node(state)
        assert result["next_action"] == "generate"


class TestImageAnalyzerNode:
    @patch("app.agents.nodes.detect_defects")
    @patch("app.agents.nodes.resize_for_inference")
    @patch("app.agents.nodes.validate_image")
    @patch("app.agents.nodes.load_image")
    def test_node_with_detection(
        self, mock_load, mock_validate, mock_resize, mock_detect, sample_image_bytes
    ):
        from PIL import Image
        from app.agents.nodes import image_analyzer_node
        from app.vision.detector import BoundingBox, DetectionResult

        mock_img = Image.new("RGB", (200, 200))
        mock_load.return_value = mock_img
        mock_validate.return_value = (True, "OK")
        mock_resize.return_value = mock_img

        mock_result = MagicMock(spec=DetectionResult)
        mock_result.primary_defect = BoundingBox("scratch", 0.91, 10, 10, 100, 100)
        mock_result.annotated_image = mock_img
        mock_result.to_dict.return_value = {"all_detections": [], "has_defect": True, "primary_defect": None}
        mock_detect.return_value = mock_result

        state = {"image_bytes": sample_image_bytes}
        result = image_analyzer_node(state)

        assert result["defect_label"] == "scratch"
        assert result["defect_confidence"] == pytest.approx(0.91)
        assert result["next_action"] == "enhance_query"

    def test_node_missing_image(self):
        from app.agents.nodes import image_analyzer_node

        result = image_analyzer_node({})
        assert result["next_action"] == "error"
        assert "No image" in result["error"]


class TestSolutionGeneratorNode:
    @patch("app.agents.nodes.get_llm")
    def test_generates_valid_json(self, mock_get_llm):
        import json
        from app.agents.nodes import solution_generator_node

        mock_llm = MagicMock()
        mock_response = MagicMock()
        mock_response.content = json.dumps({
            "defect_summary": "Surface scratch detected.",
            "root_cause": "Abrasive contact.",
            "step_by_step_fix": ["Step 1", "Step 2"],
            "safety_warnings": ["Wear PPE"],
            "when_to_escalate": "If structural.",
            "confidence_assessment": "High",
            "references": ["Source 1"],
        })
        mock_llm.invoke.return_value = mock_response
        mock_get_llm.return_value = mock_llm

        state = {
            "defect_label": "scratch",
            "defect_confidence": 0.88,
            "user_query": "How do I fix it?",
            "context_text": "Some context.",
        }
        result = solution_generator_node(state)

        assert "solution" in result
        assert "root_cause" in result["solution"]
        assert result["solution"]["root_cause"] == "Abrasive contact."

    @patch("app.agents.nodes.get_llm")
    def test_handles_invalid_json_gracefully(self, mock_get_llm):
        from app.agents.nodes import solution_generator_node

        mock_llm = MagicMock()
        mock_response = MagicMock()
        mock_response.content = "This is not JSON at all."
        mock_llm.invoke.return_value = mock_response
        mock_get_llm.return_value = mock_llm

        state = {
            "defect_label": "unknown",
            "defect_confidence": 0.5,
            "user_query": "?",
            "context_text": "ctx",
        }
        result = solution_generator_node(state)
        # Should fall back gracefully
        assert "solution" in result
        assert "step_by_step_fix" in result["solution"]
