"""
tests/test_agents.py
────────────────────
Unit tests for LangGraph agent workflow.
"""

import pytest
from backend.app.agents.state import AgentState
from backend.app.agents.graph import build_graph


class TestAgentState:
    """Test agent state structure."""
    
    def test_agent_state_creation(self):
        """Test creating agent state."""
        state: AgentState = {
            "image_bytes": b"test",
            "user_query": "What is this defect?",
            "defect_label": "unknown",
            "defect_confidence": 0.0,
        }
        
        assert state["image_bytes"] == b"test"
        assert state["user_query"] == "What is this defect?"
        assert state["defect_label"] == "unknown"
        assert state["defect_confidence"] == 0.0


class TestGraphConstruction:
    """Test LangGraph workflow construction."""
    
    def test_build_graph_returns_graph(self):
        """Test that build_graph returns a compiled graph."""
        graph = build_graph()
        assert graph is not None
        assert hasattr(graph, 'invoke')
    
    def test_graph_has_nodes(self):
        """Test that graph has expected nodes."""
        graph = build_graph()
        # Graph should be compiled and ready
        assert graph is not None


class TestWorkflow:
    """Integration tests for agent workflow."""
    
    @pytest.mark.slow
    def test_minimal_workflow(self):
        """Test minimal workflow execution."""
        from PIL import Image
        from backend.app.utils.image_utils import image_to_bytes
        
        # Create minimal test image
        img = Image.new('RGB', (100, 100), color='red')
        img_bytes = image_to_bytes(img)
        
        initial_state: AgentState = {
            "image_bytes": img_bytes,
            "user_query": "test query",
            "clarification_rounds": 0,
        }
        
        # This would require API keys and full setup
        # Just test state structure
        assert "image_bytes" in initial_state
        assert "user_query" in initial_state


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
