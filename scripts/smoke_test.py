import sys
sys.path.insert(0, "backend")

from app.core.config import settings
from app.rag.retriever import retrieve, format_context
from app.vision.detector import DetectionResult, BoundingBox
from app.agents.state import AgentState
from app.agents.graph import build_graph

# Quick retrieval test
results = retrieve("surface scratch metal", top_k=3)
print(f"[OK] Retriever: {len(results)} results returned")
for r in results:
    print(f"     -> {r['title']} (score={r['score']:.3f})")

# Build and validate graph
g = build_graph()
print(f"[OK] LangGraph graph compiled with nodes: {list(g.nodes.keys())}")
print("All imports and pipeline checks PASSED.")
