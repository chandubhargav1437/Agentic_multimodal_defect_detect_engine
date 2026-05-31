"""
frontend/app.py
────────────────
Gradio UI for the Agentic Multimodal Defect Diagnostic Engine.

Features:
  - Image upload with live preview + annotated result
  - Free-text query input
  - Multi-turn clarification support
  - Structured solution display (root cause, steps, safety, escalation)
  - Confidence badge
  - Detected defect label

Run:
  # from project root
  python frontend/app.py
"""

import json
import sys
from io import BytesIO
from pathlib import Path
from typing import Optional

import gradio as gr
from PIL import Image
from loguru import logger

# ── Path setup so backend modules are importable ──────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.agents.graph import run_graph, resume_graph
from app.agents.state import AgentState
from app.core.config import settings
from app.utils.image_utils import image_to_bytes, load_image


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Pipeline bridge
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def run_pipeline(image: Optional[Image.Image], query: str, state_store: dict):
    """
    First-run: invoke the full LangGraph pipeline.

    Returns:
        annotated_image, defect_label, confidence_text,
        solution_md, clarification_q, updated_state_store
    """
    if image is None:
        return None, "", "", "⚠️ Please upload an image.", "", state_store

    img_bytes = image_to_bytes(load_image(image), fmt="PNG")
    query = query.strip() or "What is the defect and how do I fix it?"

    initial_state: AgentState = {
        "image_bytes": img_bytes,
        "user_query": query,
        "clarification_rounds": 0,
    }

    result = run_graph(initial_state)

    # ── Annotated image ────────────────────────────────────────────────────
    ann_bytes_or_b64 = result.get("annotated_image_bytes")
    logger.info(f"🔍 DEBUG: annotated_image_bytes type: {type(ann_bytes_or_b64)}")
    logger.info(f"🔍 DEBUG: annotated_image_bytes exists: {ann_bytes_or_b64 is not None}")
    
    if ann_bytes_or_b64:
        # Check if it's base64 string (from API) or bytes (from direct call)
        if isinstance(ann_bytes_or_b64, str):
            import base64
            logger.info("🔍 DEBUG: Decoding base64 string")
            ann_bytes = base64.b64decode(ann_bytes_or_b64)
            logger.info(f"🔍 DEBUG: Decoded {len(ann_bytes)} bytes from base64")
        else:
            logger.info("🔍 DEBUG: Using bytes directly")
            ann_bytes = ann_bytes_or_b64
            logger.info(f"🔍 DEBUG: Got {len(ann_bytes)} bytes directly")
        
        try:
            ann_image = Image.open(BytesIO(ann_bytes))
            logger.success(f"✅ DEBUG: Annotated image loaded successfully: {ann_image.size}, mode={ann_image.mode}")
            
            # Save a copy for debugging
            debug_path = ROOT / "debug_frontend_annotated.jpg"
            ann_image.save(debug_path)
            logger.info(f"💾 DEBUG: Saved annotated image to {debug_path}")
        except Exception as e:
            logger.error(f"❌ DEBUG: Failed to load annotated image: {e}")
            ann_image = image  # Fallback to original
    else:
        logger.warning("⚠️ DEBUG: No annotated_image_bytes in result! Using original image.")
        logger.warning(f"⚠️ DEBUG: Result keys: {list(result.keys())}")
        ann_image = image  # Use original image as fallback

    # ── Defect info ────────────────────────────────────────────────────────
    label = result.get("defect_label", "unknown")
    conf = result.get("defect_confidence", 0.0)
    conf_pct = f"{conf:.1%}"

    # ── Clarification? ─────────────────────────────────────────────────────
    clarification_q = result.get("clarification_question", "")

    # ── Solution ───────────────────────────────────────────────────────────
    solution = result.get("solution", {})
    solution_md = _format_solution(solution) if solution else ""

    # Store serialisable state for clarification round
    safe_state = {k: v for k, v in result.items() if not isinstance(v, (bytes, bytearray))}
    state_store = {"last_state": safe_state, "image_bytes": img_bytes}

    return ann_image, label, conf_pct, solution_md, clarification_q, state_store


def submit_clarification(answer: str, state_store: dict):
    """
    Resume pipeline after user answers the clarification question.
    """
    if not answer.strip():
        return state_store.get("last_state", {}).get("solution", {}), "", state_store

    last_state: AgentState = state_store.get("last_state", {})
    # Re-inject raw image bytes
    last_state["image_bytes"] = state_store.get("image_bytes", b"")

    result = resume_graph(last_state, answer)

    solution = result.get("solution", {})
    solution_md = _format_solution(solution)

    safe_state = {k: v for k, v in result.items() if not isinstance(v, (bytes, bytearray))}
    state_store["last_state"] = safe_state

    return solution_md, "", state_store


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Formatting helpers
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def _format_solution(sol: dict) -> str:
    if not sol:
        return ""

    parts = []

    if summary := sol.get("defect_summary"):
        parts.append(f"## 🔍 Defect Summary\n{summary}")

    # Enhanced confidence display with breakdown
    if breakdown := sol.get("confidence_breakdown"):
        composite = sol.get("composite_confidence", "N/A")
        level = sol.get("composite_confidence_level", "Unknown")
        
        # Color-code confidence level
        if level == "High":
            emoji = "🟢"
        elif level == "Medium":
            emoji = "🟡"
        else:
            emoji = "🔴"
        
        conf_text = f"{emoji} **Composite Confidence: {composite} ({level})**\n\n"
        conf_text += "**Confidence Breakdown:**\n"
        conf_text += f"- YOLOv8 Detection: {breakdown.get('yolo_detection', 'N/A')}\n"
        conf_text += f"- Knowledge Retrieval: {breakdown.get('knowledge_retrieval', 'N/A')}\n"
        conf_text += f"- LLM Analysis: {breakdown.get('llm_analysis', 'N/A')}\n"
        conf_text += f"- **Final Score: {breakdown.get('final_composite', 'N/A')}**"
        
        parts.append(f"## 📊 Multi-Factor Confidence Analysis\n{conf_text}")
    elif confidence := sol.get("confidence_assessment"):
        parts.append(f"## 📊 Confidence Assessment\n{confidence}")

    if root_cause := sol.get("root_cause"):
        parts.append(f"## 🧠 Root Cause\n{root_cause}")

    if steps := sol.get("step_by_step_fix"):
        step_list = "\n".join(f"{i+1}. {s}" for i, s in enumerate(steps))
        parts.append(f"## 🛠️ Step-by-Step Remediation\n{step_list}")

    if warnings := sol.get("safety_warnings"):
        warn_list = "\n".join(f"⚠️ {w}" for w in warnings)
        parts.append(f"## ⚠️ Safety Warnings\n{warn_list}")

    if escalate := sol.get("when_to_escalate"):
        parts.append(f"## 🚨 When to Escalate\n{escalate}")

    if refs := sol.get("references"):
        ref_list = "\n".join(f"- {r}" for r in refs)
        parts.append(f"## 📚 References\n{ref_list}")

    return "\n\n---\n\n".join(parts)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Custom CSS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CUSTOM_CSS = """
/* ── Global ──────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif !important; }

body, .gradio-container {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e) !important;
    min-height: 100vh;
}

/* ── Header ──────────────────────────────────────────────────────────── */
.app-header {
    background: linear-gradient(90deg, #6c63ff, #e040fb, #ff6584);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2.2rem;
    font-weight: 700;
    text-align: center;
    padding: 1rem 0 0.2rem;
    letter-spacing: -0.5px;
}

.app-subtitle {
    color: #a0aec0;
    text-align: center;
    font-size: 0.95rem;
    margin-bottom: 1.5rem;
}

/* ── Cards ───────────────────────────────────────────────────────────── */
.card {
    background: rgba(255, 255, 255, 0.05) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 16px !important;
    backdrop-filter: blur(12px);
    padding: 1rem;
}

/* ── Buttons ─────────────────────────────────────────────────────────── */
#analyze-btn {
    background: linear-gradient(90deg, #6c63ff, #e040fb) !important;
    border: none !important;
    border-radius: 12px !important;
    color: white !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    padding: 0.75rem 2rem !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 20px rgba(108, 99, 255, 0.4) !important;
}
#analyze-btn:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(108, 99, 255, 0.6) !important;
}

#clarify-btn {
    background: linear-gradient(90deg, #ff6584, #e040fb) !important;
    border: none !important;
    border-radius: 12px !important;
    color: white !important;
    font-weight: 600 !important;
}

/* ── Defect badge ────────────────────────────────────────────────────── */
#defect-label .wrap {
    background: rgba(108, 99, 255, 0.2) !important;
    border: 1px solid #6c63ff !important;
    border-radius: 10px !important;
    color: #c4b5fd !important;
    font-weight: 600 !important;
}

#confidence .wrap {
    background: rgba(224, 64, 251, 0.15) !important;
    border: 1px solid #e040fb !important;
    border-radius: 10px !important;
    color: #f0abfc !important;
    font-weight: 600 !important;
}

/* ── Solution markdown ───────────────────────────────────────────────── */
#solution-out {
    background: rgba(255, 255, 255, 0.04) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 14px !important;
    padding: 1rem !important;
    color: #ffffff !important;
}

#solution-out h2 {
    color: #ffffff !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    margin-top: 1.2rem !important;
}

#solution-out p,
#solution-out li,
#solution-out strong,
#solution-out em,
#solution-out code,
#solution-out span {
    color: #ffffff !important;
}

/* ── Clarification box ───────────────────────────────────────────────── */
#clarify-box {
    background: rgba(224, 64, 251, 0.08) !important;
    border: 1px solid rgba(224, 64, 251, 0.35) !important;
    border-radius: 12px !important;
    padding: 0.8rem !important;
    color: #f0abfc !important;
}

/* ── Tabs ────────────────────────────────────────────────────────────── */
.tab-nav button {
    color: #a0aec0 !important;
    border-bottom: 2px solid transparent !important;
}
.tab-nav button.selected {
    color: #a78bfa !important;
    border-bottom: 2px solid #a78bfa !important;
    font-weight: 600 !important;
}

/* ── Image areas ─────────────────────────────────────────────────────── */
.image-container {
    border-radius: 12px !important;
    overflow: hidden !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
}

/* ── Scrollbar ───────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #6c63ff; border-radius: 3px; }
"""


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Gradio application
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def build_ui():
    with gr.Blocks(
        title="Agentic Defect Diagnostic Engine",
        css=CUSTOM_CSS,
        theme=gr.themes.Base(
            primary_hue=gr.themes.colors.purple,
            secondary_hue=gr.themes.colors.pink,
            neutral_hue=gr.themes.colors.slate,
            font=[gr.themes.GoogleFont("Inter"), "sans-serif"],
        ),
    ) as demo:

        # ── Header ────────────────────────────────────────────────────────
        gr.HTML("""
        <div class="app-header">🔬 Agentic Defect Diagnostic Engine</div>
        <div class="app-subtitle">
            YOLOv8 · bge-m3 Embeddings · FAISS RAG · LangGraph Agents · LLM Reasoning
        </div>
        """)

        # ── State ──────────────────────────────────────────────────────────
        state_store = gr.State({})

        # ── Main layout ───────────────────────────────────────────────────
        with gr.Row():
            # LEFT: Input panel
            with gr.Column(scale=1, elem_classes=["card"]):
                gr.Markdown("### 📤 Upload & Query")
                input_image = gr.Image(
                    label="Defect Image",
                    type="pil",
                    image_mode="RGB",
                    elem_classes=["image-container"],
                )
                query_input = gr.Textbox(
                    label="Your Question (optional)",
                    placeholder="e.g. What is causing these surface marks? How do I fix them?",
                    lines=3,
                )
                analyze_btn = gr.Button(
                    "🚀 Analyze Defect",
                    variant="primary",
                    elem_id="analyze-btn",
                )

                gr.Markdown("---")
                gr.Markdown("#### 🔁 Clarification (if requested)")
                clarification_display = gr.Textbox(
                    label="Agent Question",
                    interactive=False,
                    elem_id="clarify-box",
                    visible=True,
                    placeholder="The agent may ask a follow-up question here …",
                )
                clarification_input = gr.Textbox(
                    label="Your Answer",
                    placeholder="Type your response here …",
                    lines=2,
                )
                clarify_btn = gr.Button(
                    "💬 Submit Answer",
                    variant="secondary",
                    elem_id="clarify-btn",
                )

            # RIGHT: Output panel
            with gr.Column(scale=2, elem_classes=["card"]):
                gr.Markdown("### 📊 Diagnostic Results")

                with gr.Row():
                    defect_label_out = gr.Textbox(
                        label="🎯 Detected Defect",
                        interactive=False,
                        elem_id="defect-label",
                        scale=2,
                    )
                    confidence_out = gr.Textbox(
                        label="📈 Confidence",
                        interactive=False,
                        elem_id="confidence",
                        scale=1,
                    )

                with gr.Tabs() as output_tabs:
                    with gr.TabItem("🖼️ Annotated Image"):
                        annotated_image_out = gr.Image(
                            label="Defect Detection (with bounding boxes)",
                            type="pil",
                            interactive=False,
                            elem_classes=["image-container"],
                        )
                    with gr.TabItem("🧾 Diagnostic Report"):
                        solution_out = gr.Markdown(
                            label="Solution",
                            elem_id="solution-out",
                            value="*Upload an image and click Analyze to see the diagnostic report.*",
                        )

        # ── Example gallery ───────────────────────────────────────────────
        with gr.Accordion("📖 How it works", open=False):
            gr.Markdown("""
## System Flow

```
Upload Image & Query
       │
       ▼
 ┌─────────────────┐
 │  YOLOv8 Vision  │  ← Detects defect class & bounding box
 └────────┬────────┘
          │
          ▼
 ┌─────────────────┐
 │  Query Enhancer │  ← LLM enriches search query with defect context
 └────────┬────────┘
          │
          ▼
 ┌─────────────────┐
 │  FAISS Retriever│  ← bge-m3 semantic search over knowledge base
 └────────┬────────┘
          │
          ▼
 ┌─────────────────┐
 │  Decision Node  │  ← Routes to Clarification or Solution
 └────────┬────────┘
          │
    ┌─────┴──────┐
    │            │
    ▼            ▼
Clarify    Generate Solution
    │            │
    └────────────┘
          │
          ▼
  Structured Report
  (Root Cause · Steps · Safety · Escalation)
```

| Component | Technology |
|---|---|
| Object Detection | YOLOv8 (Ultralytics) |
| Embeddings | BAAI/bge-m3 |
| Vector Search | FAISS (flat inner-product) |
| Agent Framework | LangGraph |
| LLM | OpenAI / Anthropic / Gemini |
| UI | Gradio |
            """)

        # ── Footer ─────────────────────────────────────────────────────────
        gr.HTML("""
        <div style="text-align:center; color:#4a5568; padding:1rem; font-size:0.8rem;">
            Agentic Multimodal Defect Diagnostic Engine &mdash;
            Powered by YOLOv8 · bge-m3 · FAISS · LangGraph
        </div>
        """)

        # ── Event handlers ─────────────────────────────────────────────────
        analyze_btn.click(
            fn=run_pipeline,
            inputs=[input_image, query_input, state_store],
            outputs=[
                annotated_image_out,
                defect_label_out,
                confidence_out,
                solution_out,
                clarification_display,
                state_store,
            ],
        )

        clarify_btn.click(
            fn=submit_clarification,
            inputs=[clarification_input, state_store],
            outputs=[solution_out, clarification_display, state_store],
        )

    return demo


if __name__ == "__main__":
    ui = build_ui()
    ui.launch(
        server_port=settings.gradio_server_port,
        share=settings.gradio_share,
        show_error=True,
    )
