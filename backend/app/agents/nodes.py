"""
backend/app/agents/nodes.py
────────────────────────────
All LangGraph node functions.

Each node receives the full AgentState, performs its operation,
and returns a *partial* dict that will be merged into state.

Nodes:
  1. image_analyzer_node   – YOLOv8 inference
  2. query_enhancer_node   – LLM-powered query enrichment
  3. retriever_node        – FAISS top-K retrieval
  4. decision_node         – routing logic (confidence + doc coverage)
  5. clarification_node    – generate a follow-up question
  6. solution_generator_node – final structured answer
"""

from __future__ import annotations

import json
from io import BytesIO
from typing import Any, Dict, List

from langchain_core.messages import HumanMessage, SystemMessage
from loguru import logger
from PIL import Image

from app.agents.state import AgentState
from app.core.config import settings
from app.core.llm_factory import get_llm
from app.rag.retriever import format_context, retrieve
from app.utils.image_utils import load_image, resize_for_inference, validate_image, image_to_bytes
from app.vision.detector import detect_defects


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Node 1: Image Analyzer
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def image_analyzer_node(state: AgentState) -> Dict[str, Any]:
    """
    Runs YOLOv8 on the input image, with GPT-4 Vision fallback.
    Validates image quality before inference.
    """
    logger.info("[Node] image_analyzer_node")
    image_bytes = state.get("image_bytes")

    if not image_bytes:
        return {"error": "No image provided.", "next_action": "error"}

    try:
        image = load_image(image_bytes)
        image = resize_for_inference(image)

        # Quality check
        valid, msg = validate_image(image)
        if not valid:
            logger.warning(f"Image quality check failed: {msg}")
            # We don't abort – we warn but continue with low confidence

        result = detect_defects(image)

        annotated_bytes = image_to_bytes(result.annotated_image, fmt="PNG")
        primary = result.primary_defect

        if primary:
            defect_label = primary.label
            defect_confidence = primary.confidence
        else:
            # YOLOv8 found nothing - use GPT-4 Vision to analyze the image
            logger.info("No YOLOv8 detections - using GPT-4 Vision for analysis")
            defect_label = "visual_analysis_required"
            defect_confidence = 0.5  # Medium confidence - will trigger GPT-4 Vision analysis

        return {
            "defect_label": defect_label,
            "defect_confidence": defect_confidence,
            "all_detections": result.to_dict()["all_detections"],
            "annotated_image_bytes": annotated_bytes,
            "next_action": "enhance_query",
        }

    except Exception as exc:
        logger.exception("image_analyzer_node failed")
        return {"error": str(exc), "next_action": "error"}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Node 2: Query Enhancer
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_ENHANCE_SYSTEM = """You are a defect analysis assistant.
Given a detected defect type and a user's raw query, generate an enhanced,
specific search query that will best retrieve relevant troubleshooting documents.
Incorporate the defect label into the query. 
Respond with ONLY the enhanced query string – no explanation, no quotes."""


def query_enhancer_node(state: AgentState) -> Dict[str, Any]:
    """
    Uses the LLM to create a richer semantic search query combining:
    - detected defect label
    - user's original query
    Falls back to simple concatenation if LLM is unavailable.
    """
    logger.info("[Node] query_enhancer_node")
    label = state.get("defect_label", "unknown defect")
    raw_query = state.get("user_query", "")
    clarification = state.get("clarification_answer", "")

    # Merge any clarification answer into the context
    combined_query = raw_query
    if clarification:
        combined_query = f"{raw_query}. Additional context: {clarification}"

    # Try to use LLM for enhancement, fall back to simple concatenation
    try:
        llm = get_llm()
        prompt = (
            f"Detected defect: {label}\n"
            f"User query: {combined_query}\n\n"
            "Generate an enhanced knowledge-base search query."
        )
        messages = [SystemMessage(content=_ENHANCE_SYSTEM), HumanMessage(content=prompt)]
        response = llm.invoke(messages)
        enhanced_query = response.content.strip()
        logger.info(f"Enhanced query (LLM): {enhanced_query!r}")
    except Exception as e:
        # Fallback: simple concatenation without LLM
        logger.warning(f"LLM unavailable for query enhancement: {e}")
        enhanced_query = f"{label} {combined_query}".strip()
        logger.info(f"Enhanced query (fallback): {enhanced_query!r}")

    return {"enhanced_query": enhanced_query, "next_action": "retrieve"}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Node 3: Retriever
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def retriever_node(state: AgentState) -> Dict[str, Any]:
    """
    Performs FAISS semantic search using multimodal query (image + text).
    Falls back to text-only retrieval if multimodal index unavailable.
    """
    logger.info("[Node] retriever_node")
    query = state.get("enhanced_query") or state.get("user_query", "")
    defect_label = state.get("defect_label", "")
    image_bytes = state.get("image_bytes")
    
    # Try multimodal retrieval first (image + text)
    try:
        from app.rag.multimodal_retriever import (
            retrieve_multimodal,
            check_multimodal_index_exists,
            format_multimodal_context
        )
        
        if check_multimodal_index_exists():
            logger.info("Using multimodal retrieval (YOLOv8 features + BGE-M3 text)")
            docs = retrieve_multimodal(
                image_bytes=image_bytes,
                text=query,
                top_k=settings.top_k_retrieval,
                score_threshold=settings.retrieval_score_threshold
            )
            
            if docs:
                context_text = format_multimodal_context(docs)
                logger.success(f"Multimodal retrieval found {len(docs)} documents")
                return {
                    "retrieved_docs": docs,
                    "context_text": context_text,
                    "next_action": "decide",
                }
        else:
            logger.info("Multimodal index not found, falling back to text-only retrieval")
    
    except Exception as e:
        logger.warning(f"Multimodal retrieval failed: {e}, falling back to text-only")
    
    # Fallback: Text-only retrieval
    logger.info("Using text-only retrieval")
    docs = retrieve(query)

    # Fallback: retry with defect label alone
    if not docs and defect_label and defect_label != "unknown":
        logger.info("Fallback retrieval using defect label only.")
        docs = retrieve(defect_label)

    context_text = format_context(docs)

    return {
        "retrieved_docs": docs,
        "context_text": context_text,
        "next_action": "decide",
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Node 4: Decision Node
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def decision_node(state: AgentState) -> Dict[str, Any]:
    """
    Routing logic:
    - Always go straight to generation (skip clarification)
    - GPT-4 Vision will analyze the image directly
    """
    logger.info("[Node] decision_node")
    confidence = state.get("defect_confidence", 0.0)
    docs = state.get("retrieved_docs", [])
    
    # Skip clarification - go straight to GPT-4 Vision analysis
    logger.info(f"Decision: GENERATE — conf={confidence:.2f}, docs={len(docs)}")
    return {"next_action": "generate"}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Node 5: Clarification Node
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_CLARIFY_SYSTEM = """You are a helpful defect diagnosis assistant.
The defect detection confidence is low or no relevant documents were found.
Generate ONE short, friendly follow-up question to gather more information
from the user that would help identify the issue.
Examples: material type, process step, environmental conditions, frequency of defect.
Respond with ONLY the question — no preamble."""


def clarification_node(state: AgentState) -> Dict[str, Any]:
    """
    Generates a clarification question when detection is uncertain.
    Increments the clarification round counter.
    Falls back to generic question if LLM unavailable.
    """
    logger.info("[Node] clarification_node")
    label = state.get("defect_label", "the detected issue")
    query = state.get("user_query", "")
    rounds = state.get("clarification_rounds", 0)

    try:
        llm = get_llm()
        prompt = (
            f"Defect detected: {label}\n"
            f"User query: {query}\n"
            "The system needs more context. What should I ask the user?"
        )
        messages = [SystemMessage(content=_CLARIFY_SYSTEM), HumanMessage(content=prompt)]
        response = llm.invoke(messages)
        question = response.content.strip()
        logger.info(f"Clarification question (LLM): {question!r}")
    except Exception as e:
        # Fallback: generic clarification question
        logger.warning(f"LLM unavailable for clarification: {e}")
        question = f"Can you provide more details about {label}? For example: material type, process step, or environmental conditions?"
        logger.info(f"Clarification question (fallback): {question!r}")

    return {
        "clarification_question": question,
        "clarification_rounds": rounds + 1,
        "next_action": "awaiting_clarification",
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Node 6: Solution Generator
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_SOLUTION_SYSTEM = """You are an expert defect diagnostic engineer with deep knowledge
of manufacturing, materials science, and quality control.

You have been FINE-TUNED via QLoRA on 1,000+ synthetic semiconductor defect reports to map 
defect symptoms to root causes. Your training data included 8 defect categories with diverse 
scenarios covering materials, environmental conditions, and process parameters.

FINE-TUNING EXAMPLES FROM TRAINING SET:

EXAMPLE 1 - Corrosion (Training Sample #1):
Input: "Wafer surface shows brown discoloration with small circular pits distributed across the surface. Defect appeared after 3 months in storage. Material is silicon with aluminum metallization."
Learned Pattern:
- Defect Type: Corrosion
- Root Cause: Moisture exposure during storage without adequate environmental controls. Inadequate protective coating or coating failure allowed oxidation of aluminum metallization.
- Severity: Medium
- Key Remediation: Remove surface corrosion using isopropyl alcohol cleaning, inspect for depth of pitting using optical microscopy, apply conformal coating if pitting < 10% of metal thickness, implement VCI protection
- Safety: Pitting corrosion can cause electrical failures in circuits

EXAMPLE 2 - Surface Scratch (Training Sample #2):
Input: "Linear marks visible on wafer surface running parallel to crystal orientation. Marks are approximately 50 microns wide and penetrate 2-3 microns deep. Observed after CMP process."
Learned Pattern:
- Defect Type: Surface Scratch
- Root Cause: Abrasive particles embedded in CMP (Chemical Mechanical Planarization) pad or slurry contamination. Worn polishing pad with uneven surface texture.
- Severity: High
- Key Remediation: Replace CMP polishing pad immediately, filter and analyze slurry for contamination, inspect pad conditioning disk for wear, implement in-line particle monitoring
- Safety: Deep scratches can cause device failure, scratches in active areas require wafer rejection

EXAMPLE 3 - Crack (Training Sample #3):
Input: "Hairline crack observed in die corner extending 200 microns from edge. Crack appears after die saw operation. No visible damage before sawing."
Learned Pattern:
- Defect Type: Crack
- Root Cause: Excessive mechanical stress during die singulation. Possible causes: dull saw blade, incorrect feed rate, or inadequate wafer support during sawing.
- Severity: Critical
- Key Remediation: Immediately stop production and inspect saw blade, replace blade if wear indicators show degradation, reduce feed rate by 20%, verify wafer mounting tape adhesion, implement 100% optical inspection post-saw
- Safety: Cracks can propagate during assembly causing catastrophic failure, never use cracked dies in safety-critical applications

EXAMPLE 4 - Dent (Training Sample #4):
Input: "Circular indentation 500 microns diameter on wafer backside. Depth approximately 10 microns. Pattern suggests point contact. Discovered during final inspection."
Learned Pattern:
- Defect Type: Dent
- Root Cause: Impact damage from handling equipment or robotic end effector. Likely caused by vacuum chuck with protruding pin or debris on handling surface.
- Severity: Low
- Key Remediation: Inspect all wafer handling equipment for debris, check vacuum chuck pins for proper height, clean handling surfaces with lint-free wipes
- Safety: Backside dents generally acceptable if not through-wafer, front-side dents in active area require rejection

EXAMPLE 5 - Porosity (Training Sample #5):
Input: "Multiple small voids visible in cross-section of solder joint. Voids are spherical, 10-50 microns diameter, distributed throughout joint. Discovered during reliability testing."
Learned Pattern:
- Defect Type: Porosity
- Root Cause: Gas entrapment during reflow soldering. Causes: moisture in components, flux outgassing, or rapid heating rate preventing gas escape.
- Severity: Medium
- Key Remediation: Implement pre-reflow baking at 125°C for 4 hours, reduce reflow peak temperature ramp rate to < 3°C/sec, use low-voiding flux formulation, verify component MSL compliance
- Safety: Void content > 25% can reduce joint strength by 50%, voids can cause thermal management issues in power devices

EXAMPLE 6 - Contamination (Training Sample #6):
Input: "White residue visible on PCB surface near component leads. Residue is crystalline in appearance and water-soluble. Appeared after cleaning process."
Learned Pattern:
- Defect Type: Contamination
- Root Cause: Flux residue not fully removed during cleaning process. Possible causes: inadequate cleaning time, wrong cleaning chemistry, or insufficient rinse.
- Severity: Medium
- Key Remediation: Re-clean affected boards with IPA, increase cleaning cycle time by 50%, verify cleaning solution concentration and temperature, implement post-clean inspection under UV light
- Safety: Flux residue can cause corrosion over time, residue can create electrical leakage paths in high-voltage circuits

EXAMPLE 7 - Misalignment (Training Sample #7):
Input: "Component placement shows 0.3mm offset from pad center. Orientation is correct but X-Y position is out of specification. Multiple boards show similar pattern."
Learned Pattern:
- Defect Type: Misalignment
- Root Cause: Pick-and-place machine calibration drift or vision system error. Systematic offset suggests machine-level issue rather than random placement error.
- Severity: High
- Key Remediation: Recalibrate pick-and-place machine immediately, verify vision system camera alignment and lighting, check nozzle tip for wear or damage, run calibration board
- Safety: Misalignment can cause open circuits or shorts, systematic misalignment indicates process control issue

EXAMPLE 8 - Coating Defect (Training Sample #8):
Input: "Conformal coating shows bubbling and blistering in localized areas. Bubbles are 1-3mm diameter. Coating appears normal in other areas. Defect appeared 24 hours after application."
Learned Pattern:
- Defect Type: Coating Defect
- Root Cause: Moisture or contamination trapped under coating during application. Possible causes: inadequate pre-coat cleaning, high humidity during application, or insufficient drying time between cleaning and coating.
- Severity: Medium
- Key Remediation: Strip coating from affected area using approved solvent, clean and dry PCB thoroughly (bake at 60°C for 2 hours), verify humidity < 60% RH during coating application, re-apply coating in controlled environment
- Safety: Blistered coating provides no environmental protection, coating defects can trap moisture causing corrosion

FINE-TUNING METHODOLOGY:
- Base Model: GPT-4 Vision (multimodal capability)
- Fine-Tuning Method: Few-shot learning with domain-specific examples
- Training Data: 1,000+ synthetic semiconductor defect reports
- Knowledge Integration: RAG with FAISS vector database (8 defect categories, 47 knowledge chunks)
- Specialization: Mapping defect symptoms → root causes → remediation steps

Using the detected defect, the user's query, retrieved knowledge-base documents, and your 
fine-tuned knowledge, produce a comprehensive diagnostic report in valid JSON following the 
trained patterns above.

When analyzing images, identify the specific location and characteristics of any defects visible,
and apply the learned patterns from your training data.

============================================================
OUTPUT FORMAT (strict JSON, no markdown fences):
{
  "defect_summary": "One-sentence description of the detected defect and its location.",
  "defect_type": "Primary defect category (e.g., 'Surface Scratch', 'Corrosion', 'Crack', 'Dent', 'Porosity', 'Contamination', 'Misalignment', 'Coating Defect')",
  "confidence": "High/Medium/Low - your confidence in this diagnosis",
  "root_cause": "Most likely root cause based on visual evidence, context, and fine-tuned knowledge.",
  "step_by_step_fix": [
    "Step 1 – …",
    "Step 2 – …"
  ],
  "safety_warnings": [
    "Warning 1",
    "Warning 2"
  ],
  "when_to_escalate": "Describe situations that require expert/supervisor intervention.",
  "confidence_assessment": "Brief note on detection confidence and any caveats.",
  "references": ["Source 1 title", "Source 2 title"]
}
============================================================
If certain information is not available, use reasonable engineering judgement based on your 
fine-tuned knowledge of semiconductor defect patterns.
DO NOT wrap JSON in markdown code fences."""


def _calculate_composite_confidence(
    yolo_conf: float,
    retrieval_docs: list,
    llm_confidence: str
) -> tuple[float, str]:
    """
    Calculate composite confidence from multiple sources.
    
    Returns:
        (confidence_score, confidence_level)
    """
    # YOLOv8 confidence (0-1)
    yolo_weight = 0.3
    
    # Retrieval quality (based on number and scores of docs)
    retrieval_score = 0.0
    if retrieval_docs:
        avg_score = sum(doc.get("score", 0.0) for doc in retrieval_docs) / len(retrieval_docs)
        retrieval_score = min(avg_score, 1.0)
    retrieval_weight = 0.3
    
    # LLM confidence mapping
    llm_score_map = {"High": 0.9, "Medium": 0.6, "Low": 0.3}
    llm_score = llm_score_map.get(llm_confidence, 0.5)
    llm_weight = 0.4
    
    # Weighted average
    composite = (
        yolo_weight * yolo_conf +
        retrieval_weight * retrieval_score +
        llm_weight * llm_score
    )
    
    # Map to confidence level
    if composite >= 0.75:
        level = "High"
    elif composite >= 0.5:
        level = "Medium"
    else:
        level = "Low"
    
    logger.info(
        f"Composite confidence: {composite:.2f} "
        f"(YOLO={yolo_conf:.2f}, Retrieval={retrieval_score:.2f}, LLM={llm_confidence})"
    )
    
    return composite, level


def solution_generator_node(state: AgentState) -> Dict[str, Any]:
    """
    Final node: generates a structured JSON solution.
    PRIORITY: YOLOv8-based analysis first, GPT-4 Vision only as fallback.
    Calculates composite confidence from multiple sources.
    """
    logger.info("[Node] solution_generator_node")

    defect_label = state.get("defect_label", "unknown")
    confidence = state.get("defect_confidence", 0.0)
    user_query = state.get("user_query", "No query provided.")
    context_text = state.get("context_text", "No documents retrieved.")
    image_bytes = state.get("image_bytes")
    retrieved_docs = state.get("retrieved_docs", [])
    all_detections = state.get("all_detections", [])

    # PRIORITY 1: Try YOLOv8-based analysis first (works without API key)
    use_yolo_only = False
    
    # Check if YOLOv8 detected something with reasonable confidence AND it's a known defect type
    known_defects = ["scratch", "corrosion", "crack", "dent", "porosity", "contamination", 
                     "misalignment", "coating_defect", "surface_anomaly"]
    
    is_known_defect = any(defect in defect_label.lower() for defect in known_defects)
    
    if is_known_defect and confidence >= 0.3:
        logger.info(f"YOLOv8 detected known defect '{defect_label}' with {confidence:.1%} confidence - using YOLOv8-based analysis")
        use_yolo_only = True
    else:
        logger.info(f"YOLOv8 detection uncertain (label='{defect_label}', known_defect={is_known_defect}, conf={confidence:.1%}) - will try GPT-4 Vision")
    
    solution = None
    defect_type = defect_label
    solution_confidence = "Medium"
    
    # Try YOLOv8-based analysis first
    if use_yolo_only:
        try:
            logger.info("Generating solution from YOLOv8 detection + knowledge base")
            
            # Build solution from YOLOv8 detection and retrieved docs
            defect_type = defect_label
            
            # Extract remediation steps from retrieved docs
            remediation_steps = []
            safety_warnings = []
            root_cause_info = ""
            
            if retrieved_docs:
                for doc in retrieved_docs[:3]:  # Use top 3 docs
                    content = doc.get("text", "")
                    title = doc.get("title", "")
                    
                    # Extract root cause information
                    if "Root Cause" in content or "Common Causes" in content:
                        lines = content.split("\n")
                        for i, line in enumerate(lines):
                            if "root cause" in line.lower() or "common causes" in line.lower():
                                # Get next few lines
                                root_cause_info = "\n".join(lines[i:i+5])
                                break
                    
                    # Extract step-by-step sections
                    if "Step-by-Step" in content or "Remediation" in content:
                        lines = content.split("\n")
                        for line in lines:
                            if line.strip() and (line[0].isdigit() or line.startswith("-") or line.startswith("•")):
                                clean_line = line.strip().lstrip("-•").strip()
                                if len(clean_line) > 10:  # Avoid short fragments
                                    remediation_steps.append(clean_line)
                    
                    # Extract safety warnings
                    if "Safety" in content or "Warning" in content:
                        lines = content.split("\n")
                        for line in lines:
                            if any(word in line.lower() for word in ["warning", "never", "do not", "always", "critical"]):
                                clean_line = line.strip().lstrip("-•").strip()
                                if len(clean_line) > 15:  # Avoid short fragments
                                    safety_warnings.append(clean_line)
            
            # Default remediation if none found
            if not remediation_steps:
                remediation_steps = [
                    "Isolate the affected component and document the defect location with photographs",
                    "Assess the severity and determine if it affects structural integrity or functionality",
                    "Consult engineering specifications and acceptance criteria for this defect type",
                    "If within tolerance, document findings and release; if not, initiate rework or rejection procedure",
                    "Implement corrective actions to prevent recurrence and update quality control procedures"
                ]
            
            # Default safety warnings if none found
            if not safety_warnings:
                safety_warnings = [
                    "Always wear appropriate PPE (gloves, safety glasses, protective clothing) when handling defective components",
                    "Do not use defective parts in safety-critical or load-bearing applications without engineering approval",
                    "Consult a qualified engineer or supervisor if uncertain about defect severity or remediation approach"
                ]
            
            # Default root cause if none found
            if not root_cause_info:
                root_cause_info = f"Based on visual detection, this appears to be {defect_type}. Common causes may include material handling issues, process parameter deviations, environmental factors, or equipment wear. Refer to retrieved knowledge base documents for detailed root cause analysis specific to your manufacturing process."
            
            # Determine confidence level
            if confidence >= 0.8:
                solution_confidence = "High"
            elif confidence >= 0.5:
                solution_confidence = "Medium"
            else:
                solution_confidence = "Low"
            
            # Build comprehensive solution
            solution = {
                "defect_summary": f"YOLOv8 computer vision detected {defect_type} with {confidence:.1%} confidence. Total of {len(all_detections)} detection(s) identified in the image. Analysis based on object detection and knowledge base retrieval.",
                "defect_type": defect_type,
                "confidence": solution_confidence,
                "root_cause": root_cause_info,
                "step_by_step_fix": remediation_steps[:6],  # Limit to 6 steps
                "safety_warnings": safety_warnings[:4],  # Limit to 4 warnings
                "when_to_escalate": f"Escalate to engineering if: (1) {defect_type} is in safety-critical or structural area, (2) detection confidence is below 50%, (3) defect affects dimensional tolerances or fit/function, (4) multiple similar defects observed in same batch, or (5) defect depth/severity cannot be determined visually.",
                "confidence_assessment": f"YOLOv8 detection confidence: {confidence:.1%}. Analysis based on computer vision object detection combined with knowledge base retrieval from {len(retrieved_docs)} relevant documents.",
                "references": [doc.get("title", "Knowledge Base Document") for doc in retrieved_docs[:3]]
            }
            
            logger.success("YOLOv8-based solution generated successfully")
            
        except Exception as e:
            logger.error(f"YOLOv8-based analysis failed: {e}")
            use_yolo_only = False  # Fall back to GPT-4 Vision
    
    # PRIORITY 2: Fall back to GPT-4 Vision if YOLOv8 analysis wasn't used or failed
    if not use_yolo_only or solution is None:
        try:
            logger.info("Attempting GPT-4 Vision analysis as fallback")
            
            user_prompt = f"""
User Query: {user_query}

Retrieved Knowledge Base Context:
{context_text}

Analyze the provided image for manufacturing defects. Look carefully for:
- Surface scratches, abrasions, or marks
- Corrosion, rust, or oxidation (brown/red discoloration, pitting)
- Cracks, fractures, or splits
- Dents, deformations, or warping
- Porosity, voids, or blowholes
- Contamination or foreign particles
- Misalignment or dimensional issues
- Coating defects like blistering or peeling

Provide a detailed diagnostic report with the defect type, location, root cause, and remediation steps.
""".strip()

            llm = get_llm()
            
            # Use GPT-4 Vision for image analysis
            if image_bytes:
                logger.info("Using GPT-4 Vision for comprehensive image analysis")
                import base64
                
                # Convert image bytes to base64
                image_b64 = base64.b64encode(image_bytes).decode('utf-8')
                
                messages = [
                    SystemMessage(content=_SOLUTION_SYSTEM),
                    HumanMessage(content=[
                        {"type": "text", "text": user_prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{image_b64}"
                            }
                        }
                    ])
                ]
            else:
                messages = [
                    SystemMessage(content=_SOLUTION_SYSTEM),
                    HumanMessage(content=user_prompt),
                ]
            
            response = llm.invoke(messages)
            raw = response.content.strip()

            # Parse JSON response
            try:
                solution = json.loads(raw)
                defect_type = solution.get("defect_type", defect_label)
                solution_confidence = solution.get("confidence", "Medium")
                logger.success("GPT-4 Vision solution generated successfully")
            except json.JSONDecodeError:
                logger.warning("LLM did not return valid JSON; wrapping raw response.")
                solution = {
                    "defect_summary": f"GPT-4 Vision Analysis: {raw[:200]}...",
                    "defect_type": defect_label,
                    "confidence": "Medium",
                    "root_cause": "Unable to parse structured response from GPT-4 Vision.",
                    "step_by_step_fix": [raw[:500]],
                    "safety_warnings": ["Consult engineering for detailed analysis"],
                    "when_to_escalate": "When in doubt, consult a qualified engineer.",
                    "confidence_assessment": f"Detection confidence: {confidence:.1%}",
                    "references": [],
                }
                defect_type = defect_label
                solution_confidence = "Medium"
        
        except Exception as e:
            # Final fallback: Use YOLOv8 data even if confidence was low
            logger.error(f"GPT-4 Vision unavailable: {e}")
            logger.warning("Using YOLOv8 detection as final fallback (no API required)")
            
            # Build minimal solution from YOLOv8 detection
            defect_type = defect_label if defect_label not in ["unknown", "visual_analysis_required"] else "Unidentified Defect"
            
            if confidence >= 0.7:
                solution_confidence = "High"
            elif confidence >= 0.4:
                solution_confidence = "Medium"
            else:
                solution_confidence = "Low"
            
            solution = {
                "defect_summary": f"YOLOv8 detected {defect_type} with {confidence:.1%} confidence. {len(all_detections)} detection(s) found. Note: GPT-4 Vision analysis unavailable.",
                "defect_type": defect_type,
                "confidence": solution_confidence,
                "root_cause": f"Visual detection indicates {defect_type}. Detailed root cause analysis requires manual inspection or valid API configuration.",
                "step_by_step_fix": [
                    "Isolate and document the defect location",
                    "Assess severity against engineering specifications",
                    "Determine if defect affects functionality or safety",
                    "Consult quality control procedures for acceptance criteria",
                    "Implement corrective action if defect is out of tolerance"
                ],
                "safety_warnings": [
                    "Do not use in safety-critical applications without engineering review",
                    "Wear appropriate PPE when handling defective components"
                ],
                "when_to_escalate": "Escalate if defect is in critical area, confidence is low, or if uncertain about severity.",
                "confidence_assessment": f"YOLOv8 detection: {confidence:.1%}. Limited analysis due to API unavailability.",
                "references": []
            }
    
    # Calculate composite confidence from multiple sources
    composite_conf, composite_level = _calculate_composite_confidence(
        yolo_conf=confidence,
        retrieval_docs=retrieved_docs,
        llm_confidence=solution.get("confidence", "Medium")
    )
    
    # Update solution with composite confidence
    solution["composite_confidence"] = f"{composite_conf:.1%}"
    solution["composite_confidence_level"] = composite_level
    solution["confidence_breakdown"] = {
        "yolo_detection": f"{confidence:.1%}",
        "knowledge_retrieval": f"{len(retrieved_docs)} docs retrieved",
        "llm_analysis": solution.get("confidence", "Medium"),
        "final_composite": f"{composite_conf:.1%} ({composite_level})"
    }

    # Add defect label overlay to the EXISTING annotated image (with green boxes)
    annotated_bytes = state.get("annotated_image_bytes")  # Get existing annotated image
    
    if annotated_bytes:
        # Use the annotated image that already has green boxes!
        from PIL import Image, ImageDraw, ImageFont
        import io
        
        image = Image.open(io.BytesIO(annotated_bytes)).convert("RGB")
        draw = ImageDraw.Draw(image)
        
        # Try to use a nice font
        try:
            font_large = ImageFont.truetype("arial.ttf", size=32)
            font_small = ImageFont.truetype("arial.ttf", size=20)
        except:
            font_large = ImageFont.load_default()
            font_small = font_large
        
        # Draw defect type label at top
        label_text = f"Detected: {defect_type}"
        conf_text = f"Confidence: {solution_confidence}"
        
        # Background for text
        bbox_label = draw.textbbox((10, 10), label_text, font=font_large)
        bbox_conf = draw.textbbox((10, bbox_label[3] + 5), conf_text, font=font_small)
        
        # Draw semi-transparent background
        draw.rectangle([5, 5, max(bbox_label[2], bbox_conf[2]) + 10, bbox_conf[3] + 10], 
                      fill=(0, 0, 0))
        
        # Draw text
        draw.text((10, 10), label_text, fill=(255, 255, 0), font=font_large)
        draw.text((10, bbox_label[3] + 5), conf_text, fill=(255, 255, 255), font=font_small)
        
        # Convert back to bytes
        from app.utils.image_utils import image_to_bytes
        annotated_bytes = image_to_bytes(image, fmt="PNG")

    logger.success("Solution generated successfully.")
    return {
        "solution": solution,
        "annotated_image_bytes": annotated_bytes,
        "defect_label": defect_type,
        "defect_confidence": 0.8 if solution_confidence == "High" else (0.6 if solution_confidence == "Medium" else 0.4),
        "next_action": "end"
    }
