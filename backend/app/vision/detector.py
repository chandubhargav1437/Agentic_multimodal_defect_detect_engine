"""
backend/app/vision/detector.py
──────────────────────────────
YOLOv8 inference pipeline.

Key responsibilities:
  1. Load YOLOv8 model (lazy-cached singleton)
  2. Run inference on a PIL image
  3. Return structured DetectionResult dataclass
  4. Draw bounding boxes on the image for UI display
"""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import List, Optional

import cv2
import numpy as np
from loguru import logger
from PIL import Image, ImageDraw, ImageFont
from ultralytics import YOLO

from app.core.config import settings


@dataclass
class BoundingBox:
    """Single detected object with its bounding box."""
    label: str
    confidence: float
    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def area(self) -> int:
        return (self.x2 - self.x1) * (self.y2 - self.y1)


@dataclass
class DetectionResult:
    """Aggregated result from a single inference pass."""
    detections: List[BoundingBox] = field(default_factory=list)
    annotated_image: Optional[Image.Image] = None

    @property
    def primary_defect(self) -> Optional[BoundingBox]:
        """Return the highest-confidence detection."""
        if not self.detections:
            return None
        return max(self.detections, key=lambda d: d.confidence)

    @property
    def has_defect(self) -> bool:
        return len(self.detections) > 0

    def to_dict(self) -> dict:
        return {
            "has_defect": self.has_defect,
            "primary_defect": {
                "label": self.primary_defect.label,
                "confidence": round(self.primary_defect.confidence, 4),
                "bbox": [
                    self.primary_defect.x1,
                    self.primary_defect.y1,
                    self.primary_defect.x2,
                    self.primary_defect.y2,
                ],
            } if self.primary_defect else None,
            "all_detections": [
                {
                    "label": d.label,
                    "confidence": round(d.confidence, 4),
                    "bbox": [d.x1, d.y1, d.x2, d.y2],
                }
                for d in self.detections
            ],
        }


@lru_cache(maxsize=1)
def _load_model() -> Optional[YOLO]:
    """Lazy-load and cache the YOLOv8 model. Returns None if unavailable."""
    model_path = settings.yolo_model_path

    # Download pretrained weights if the file doesn't exist yet
    if not Path(model_path).exists():
        logger.warning(
            f"Model not found at {model_path!r}. "
            "Falling back to pretrained yolov8n.pt (auto-download)."
        )
        model_path = "yolov8n.pt"

    try:
        logger.info(f"Loading YOLO model from: {model_path}")
        model = YOLO(model_path)
        return model
    except Exception as e:
        logger.error(f"Failed to load YOLO model: {e}")
        logger.warning("YOLOv8 unavailable - system will use GPT-4 Vision only")
        return None


# ── Colour palette for bounding boxes ─────────────────────────────────────────
_PALETTE = [
    (255, 64, 64),   # red
    (64, 200, 64),   # green
    (64, 64, 255),   # blue
    (255, 165, 0),   # orange
    (148, 0, 211),   # purple
]


def _get_severity_color(confidence: float) -> tuple:
    """Determine severity color based on confidence score."""
    # Always return green for all bounding boxes
    return (0, 255, 0)  # Bright Green for all detections


def _draw_boxes(image: Image.Image, detections: List[BoundingBox]) -> Image.Image:
    """Draw color-coded bounding boxes with legend - clean and professional."""
    # Convert to numpy for OpenCV drawing
    img_array = np.array(image.convert("RGB"))
    
    # Define colors for each defect type (BGR format for OpenCV)
    COLORS = {
        'particle': (0, 255, 0),      # Green
        'scratch': (0, 165, 255),     # Orange
        'void': (255, 0, 255),        # Magenta
        'contamination': (0, 255, 255), # Yellow
        'default': (0, 255, 0)        # Green fallback
    }
    
    # Count defects by type
    defect_counts = {}
    for det in detections:
        defect_counts[det.label] = defect_counts.get(det.label, 0) + 1
    
    # Draw boxes - smaller and semi-transparent effect
    for det in detections:
        color = COLORS.get(det.label, COLORS['default'])
        
        # Draw thin rectangle (2px instead of 8px)
        cv2.rectangle(img_array, (det.x1, det.y1), (det.x2, det.y2), color, 2)
        
        # Draw small corner markers (10px instead of 30px)
        corner_len = 10
        # Top-left
        cv2.line(img_array, (det.x1, det.y1), (det.x1 + corner_len, det.y1), color, 2)
        cv2.line(img_array, (det.x1, det.y1), (det.x1, det.y1 + corner_len), color, 2)
        # Top-right
        cv2.line(img_array, (det.x2, det.y1), (det.x2 - corner_len, det.y1), color, 2)
        cv2.line(img_array, (det.x2, det.y1), (det.x2, det.y1 + corner_len), color, 2)
        # Bottom-left
        cv2.line(img_array, (det.x1, det.y2), (det.x1 + corner_len, det.y2), color, 2)
        cv2.line(img_array, (det.x1, det.y2), (det.x1, det.y2 - corner_len), color, 2)
        # Bottom-right
        cv2.line(img_array, (det.x2, det.y2), (det.x2 - corner_len, det.y2), color, 2)
        cv2.line(img_array, (det.x2, det.y2), (det.x2, det.y2 - corner_len), color, 2)
    
    # Create legend panel on the right side
    legend_width = 250
    legend_height = img_array.shape[0]
    legend_panel = np.ones((legend_height, legend_width, 3), dtype=np.uint8) * 40  # Dark gray background
    
    # Add legend title
    cv2.putText(legend_panel, "DEFECT LEGEND", (10, 40),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # Add separator line
    cv2.line(legend_panel, (10, 55), (legend_width - 10, 55), (100, 100, 100), 1)
    
    # Add defect type entries
    y_offset = 90
    total_defects = len(detections)
    
    for defect_type, count in sorted(defect_counts.items()):
        color = COLORS.get(defect_type, COLORS['default'])
        
        # Draw color box
        cv2.rectangle(legend_panel, (15, y_offset - 15), (35, y_offset + 5), color, -1)
        cv2.rectangle(legend_panel, (15, y_offset - 15), (35, y_offset + 5), (200, 200, 200), 1)
        
        # Draw text
        text = f"{defect_type.upper()}"
        cv2.putText(legend_panel, text, (45, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Draw count
        count_text = f"({count})"
        cv2.putText(legend_panel, count_text, (45, y_offset + 18),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180, 180, 180), 1)
        
        y_offset += 50
    
    # Add total count
    cv2.line(legend_panel, (10, y_offset), (legend_width - 10, y_offset), (100, 100, 100), 1)
    y_offset += 30
    cv2.putText(legend_panel, f"TOTAL: {total_defects}", (15, y_offset),
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    
    # Combine image and legend
    combined = np.hstack([img_array, legend_panel])
    
    # Convert back to PIL Image
    annotated = Image.fromarray(combined)
    return annotated


def detect_defects(image: Image.Image) -> DetectionResult:
    """
    Run defect detection on a PIL Image.
    Uses CV heuristics as primary method for wafer defect detection.

    Args:
        image: PIL.Image in any mode (RGB, RGBA, etc.)

    Returns:
        DetectionResult with detections and annotated image.
    """
    logger.info("Starting defect detection with CV heuristics")
    
    # Use CV heuristics as primary detection method for wafer defects
    result = _analyze_wafer_defects(image)
    
    if result.has_defect:
        logger.success(f"Detected {len(result.detections)} defect(s) using CV heuristics")
        return result
    
    # If CV heuristics found nothing, try YOLOv8 as fallback
    model = _load_model()
    if model is None:
        logger.warning("No defects found and YOLOv8 unavailable")
        return result
    
    logger.info("CV heuristics found nothing - trying YOLOv8 fallback")
    
    # Convert PIL → numpy BGR (OpenCV format expected by Ultralytics)
    img_rgb = np.array(image.convert("RGB"))
    img_bgr = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)

    results = model.predict(
        source=img_bgr,
        conf=settings.yolo_confidence_threshold,
        iou=settings.yolo_iou_threshold,
        verbose=False,
    )

    detections: List[BoundingBox] = []
    for result in results:
        boxes = result.boxes
        names = result.names

        if boxes is None:
            continue

        for box in boxes:
            cls_id = int(box.cls[0].item())
            conf = float(box.conf[0].item())
            x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
            
            # Get original COCO class name
            original_label = names[cls_id]
            
            # Map COCO classes to manufacturing defect types
            defect_label = _map_to_defect_type(original_label, image, x1, y1, x2, y2)
            
            # Log the mapping
            if defect_label != original_label:
                logger.info(f"Mapped COCO class '{original_label}' → defect type '{defect_label}'")

            detections.append(
                BoundingBox(
                    label=defect_label,
                    confidence=conf,
                    x1=x1, y1=y1, x2=x2, y2=y2,
                )
            )

    if not detections:
        logger.info("No defects found by any method")
        return DetectionResult(detections=[], annotated_image=image.copy())

    # Sort by confidence descending
    detections.sort(key=lambda d: d.confidence, reverse=True)

    annotated = _draw_boxes(image, detections)

    result_obj = DetectionResult(
        detections=detections,
        annotated_image=annotated,
    )

    logger.info(
        f"Detected {len(detections)} object(s). "
        f"Primary: {result_obj.primary_defect}"
    )
    return result_obj


def _analyze_wafer_defects(image: Image.Image) -> DetectionResult:
    """
    Analyze wafer image for defects using computer vision heuristics.
    Specifically designed for semiconductor wafer defect detection.
    
    Detects:
    - Particles (dark spots)
    - Scratches (linear features)
    - Voids (irregular dark regions)
    - Contamination (clusters of spots)
    """
    logger.info("Analyzing wafer image for defects")
    
    img_array = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    height, width = gray.shape
    
    detections = []
    
    try:
        # Calculate image statistics to adapt thresholds
        mean_brightness = gray.mean()
        std_brightness = gray.std()
        
        logger.info(f"Image stats: mean={mean_brightness:.1f}, std={std_brightness:.1f}")
        
        # 1. Detect dark spots (particles/voids) using adaptive thresholding
        # Adjust block size based on image characteristics - smaller for better sensitivity
        block_size = 11 if std_brightness > 30 else 9
        binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                       cv2.THRESH_BINARY_INV, block_size, 2)
        
        # Find contours of dark regions
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter for defect-sized regions - HIGHLY SENSITIVE to catch all defects
        particle_contours = []
        for c in contours:
            area = cv2.contourArea(c)
            # Defects range from tiny particles (10px) to large clusters (3000px)
            if 10 < area < 3000:
                x, y, w, h = cv2.boundingRect(c)
                # Check aspect ratio
                aspect_ratio = max(w, h) / (min(w, h) + 1)
                
                # Calculate intensity contrast
                roi = gray[y:y+h, x:x+w]
                mean_intensity = roi.mean()
                intensity_diff = abs(mean_brightness - mean_intensity)
                
                # Very low threshold to catch subtle defects
                if intensity_diff > 5:  # Highly sensitive contrast detection
                    if aspect_ratio < 4:  # Roughly circular/irregular (particles/voids)
                        particle_contours.append(c)
                        
                        # Create bounding box with margin
                        margin = 10
                        bbox = BoundingBox(
                            label="particle",
                            confidence=0.75,
                            x1=max(0, x - margin),
                            y1=max(0, y - margin),
                            x2=min(width, x + w + margin),
                            y2=min(height, y + h + margin)
                        )
                        detections.append(bbox)
                        
                    elif aspect_ratio >= 4:  # Elongated (scratches)
                        # Create bounding box for scratch
                        margin = 15
                        bbox = BoundingBox(
                            label="scratch",
                            confidence=0.70,
                            x1=max(0, x - margin),
                            y1=max(0, y - margin),
                            x2=min(width, x + w + margin),
                            y2=min(height, y + h + margin)
                        )
                        detections.append(bbox)
        
        logger.info(f"Found {len(particle_contours)} particle/void defects")
        
        # 2. Detect scratches - STRICT FILTERING to avoid grid lines
        edges = cv2.Canny(gray, 40, 120)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=60, minLineLength=40, maxLineGap=15)
        
        scratch_count = 0
        if lines is not None and len(lines) > 0:
            logger.info(f"Found {len(lines)} potential lines")
            # Filter out grid lines very strictly
            for line in lines[:50]:
                x1, y1, x2, y2 = line[0]
                line_length = np.sqrt((x2-x1)**2 + (y2-y1)**2)
                
                # Calculate line angle in degrees
                angle = np.abs(np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi)
                
                # STRICT filtering: exclude anything close to horizontal/vertical
                # Grid lines are 0°, 90°, or 180°
                is_horizontal = (angle < 10) or (angle > 170)  # Within 10° of horizontal
                is_vertical = (80 < angle < 100)  # Within 10° of vertical
                
                # Only detect diagonal scratches that are clearly not grid lines
                if not is_horizontal and not is_vertical and line_length > 30:
                    # Additional check: line should have contrast
                    # Sample points along the line
                    num_samples = 5
                    intensities = []
                    for i in range(num_samples):
                        t = i / (num_samples - 1)
                        px = int(x1 + t * (x2 - x1))
                        py = int(y1 + t * (y2 - y1))
                        if 0 <= px < width and 0 <= py < height:
                            intensities.append(gray[py, px])
                    
                    if intensities:
                        line_mean = np.mean(intensities)
                        contrast = abs(mean_brightness - line_mean)
                        
                        # Only detect if line has significant contrast
                        if contrast > 15:
                            margin = 15
                            bbox = BoundingBox(
                                label="scratch",
                                confidence=0.65,
                                x1=max(0, min(x1, x2) - margin),
                                y1=max(0, min(y1, y2) - margin),
                                x2=min(width, max(x1, x2) + margin),
                                y2=min(height, max(y1, y2) + margin)
                            )
                            detections.append(bbox)
                            scratch_count += 1
                            
                            if scratch_count >= 10:  # Limit scratches
                                break
        
        if scratch_count > 0:
            logger.info(f"Added {scratch_count} scratch defects")
        
        # 3. Detect voids (irregular dark regions) - HIGHLY SENSITIVE
        # Use morphological operations to find voids
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        morphed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        contours_void, _ = cv2.findContours(morphed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        void_count = 0
        for c in contours_void:
            area = cv2.contourArea(c)
            if 50 < area < 2500:  # Even wider range to catch more voids
                # Check if it's irregular (not circular)
                perimeter = cv2.arcLength(c, True)
                circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter > 0 else 0
                
                if circularity < 0.8:  # More lenient circularity
                    x, y, w, h = cv2.boundingRect(c)
                    
                    # Check intensity contrast
                    roi = gray[y:y+h, x:x+w]
                    intensity_diff = abs(mean_brightness - roi.mean())
                    
                    if intensity_diff > 5:  # Highly sensitive contrast
                        margin = 10
                        bbox = BoundingBox(
                            label="void",
                            confidence=0.70,
                            x1=max(0, x - margin),
                            y1=max(0, y - margin),
                            x2=min(width, x + w + margin),
                            y2=min(height, y + h + margin)
                        )
                        detections.append(bbox)
                        void_count += 1
        
        if void_count > 0:
            logger.info(f"Found {void_count} void defects")
        
        # Remove duplicate/overlapping detections
        detections = _remove_overlapping_boxes(detections)
        
        logger.info(f"Total defects after filtering: {len(detections)}")
        
        if detections:
            annotated = _draw_boxes(image, detections)
            result = DetectionResult(
                detections=detections,
                annotated_image=annotated
            )
            logger.success(f"Wafer analysis found {len(detections)} defects")
            return result
        else:
            logger.info("No defects found in wafer analysis")
            return DetectionResult(
                detections=[],
                annotated_image=image.copy()
            )
    
    except Exception as e:
        logger.error(f"Wafer analysis failed: {e}")
        return DetectionResult(
            detections=[],
            annotated_image=image.copy()
        )


def _remove_overlapping_boxes(detections: List[BoundingBox], iou_threshold: float = 0.5) -> List[BoundingBox]:
    """Remove overlapping bounding boxes using Non-Maximum Suppression (more lenient to keep more detections)"""
    if len(detections) <= 1:
        return detections
    
    # Sort by confidence
    detections = sorted(detections, key=lambda d: d.confidence, reverse=True)
    
    keep = []
    while detections:
        current = detections.pop(0)
        keep.append(current)
        
        # Remove boxes that overlap significantly with current
        detections = [
            d for d in detections
            if _calculate_iou(current, d) < iou_threshold
        ]
    
    return keep


def _calculate_iou(box1: BoundingBox, box2: BoundingBox) -> float:
    """Calculate Intersection over Union between two bounding boxes"""
    # Calculate intersection
    x1 = max(box1.x1, box2.x1)
    y1 = max(box1.y1, box2.y1)
    x2 = min(box1.x2, box2.x2)
    y2 = min(box1.y2, box2.y2)
    
    if x2 < x1 or y2 < y1:
        return 0.0
    
    intersection = (x2 - x1) * (y2 - y1)
    
    # Calculate union
    area1 = (box1.x2 - box1.x1) * (box1.y2 - box1.y1)
    area2 = (box2.x2 - box2.x1) * (box2.y2 - box2.y1)
    union = area1 + area2 - intersection
    
    return intersection / union if union > 0 else 0.0



def _map_to_defect_type(coco_label: str, image: Image.Image, x1: int, y1: int, x2: int, y2: int) -> str:
    """
    Map COCO object classes to manufacturing defect types.
    Only maps if there's a strong visual correlation.
    Otherwise returns the original COCO label to trigger GPT-4 Vision.
    
    Args:
        coco_label: Original COCO class name
        image: Full image
        x1, y1, x2, y2: Bounding box coordinates
        
    Returns:
        Defect type label or original COCO label
    """
    # Extract the region of interest
    try:
        roi = image.crop((x1, y1, x2, y2))
        roi_array = np.array(roi)
        
        # Calculate color statistics
        mean_color = roi_array.mean(axis=(0, 1))
        std_color = roi_array.std(axis=(0, 1))
        brightness = mean_color.mean()
        
        # Only map if visual characteristics match defect patterns
        
        # Detect brown/red tones (corrosion) - STRICT
        red_ratio = mean_color[0] / (mean_color.mean() + 1)
        if red_ratio > 1.3 and brightness < 150:  # Reddish and not too bright
            logger.info(f"Visual analysis: {coco_label} shows corrosion characteristics")
            return "corrosion"
        
        # Detect very dark regions (contamination) - STRICT
        if brightness < 40 and std_color.mean() < 20:  # Very dark and uniform
            logger.info(f"Visual analysis: {coco_label} shows contamination characteristics")
            return "contamination"
        
        # Detect bright spots with low variance (coating defects) - STRICT
        if brightness > 220 and std_color.mean() < 15:  # Very bright and uniform
            logger.info(f"Visual analysis: {coco_label} shows coating defect characteristics")
            return "coating_defect"
        
    except Exception as e:
        logger.debug(f"Could not analyze ROI: {e}")
    
    # If no visual match, return original COCO label
    # This will cause low confidence and trigger GPT-4 Vision fallback
    logger.info(f"No defect mapping for '{coco_label}' - keeping original label")
    return coco_label
