"""
scripts/generate_wafer_defect_data.py
──────────────────────────────────────
Generate synthetic training data for wafer map defect patterns.

This script generates realistic semiconductor wafer defect scenarios
including common wafer map patterns like:
- Center defects
- Edge defects
- Scratch patterns
- Ring patterns
- Random defects
- Localized clusters
- Zone defects

Usage:
  python scripts/generate_wafer_defect_data.py --count 100
"""

import argparse
import json
import random
from pathlib import Path
from typing import Dict, List

from loguru import logger

# Wafer defect patterns commonly seen in semiconductor manufacturing
WAFER_DEFECT_PATTERNS = {
    "center": {
        "name": "Center Defect",
        "description": "Defects concentrated in the center of the wafer",
        "causes": [
            "Chuck temperature non-uniformity",
            "Center gas flow issues",
            "Spin coating center bubble",
            "Center contact damage",
        ],
    },
    "edge": {
        "name": "Edge Defect",
        "description": "Defects concentrated at wafer edge",
        "causes": [
            "Edge bead removal (EBR) issues",
            "Edge handling damage",
            "Edge exclusion zone contamination",
            "Wafer edge chipping",
        ],
    },
    "scratch": {
        "name": "Scratch Pattern",
        "description": "Linear defect pattern across wafer",
        "causes": [
            "Robotic arm contact",
            "Particle on handling equipment",
            "CMP pad defect",
            "Wafer cassette damage",
        ],
    },
    "ring": {
        "name": "Ring Pattern",
        "description": "Circular ring of defects",
        "causes": [
            "Process chamber ring deposit",
            "Temperature gradient ring",
            "Gas flow ring pattern",
            "Spin coating edge effect",
        ],
    },
    "random": {
        "name": "Random Defects",
        "description": "Randomly distributed defects across wafer",
        "causes": [
            "Airborne particle contamination",
            "Random process variation",
            "Chemical contamination",
            "Equipment particle generation",
        ],
    },
    "cluster": {
        "name": "Localized Cluster",
        "description": "Defects clustered in specific region",
        "causes": [
            "Local contamination source",
            "Localized process non-uniformity",
            "Wafer handling damage",
            "Local equipment malfunction",
        ],
    },
    "zone": {
        "name": "Zone Defect",
        "description": "Defects in specific quadrant or zone",
        "causes": [
            "Multi-zone process imbalance",
            "Gas distribution asymmetry",
            "Temperature zone variation",
            "Equipment zone malfunction",
        ],
    },
    "half_wafer": {
        "name": "Half Wafer Pattern",
        "description": "Defects on one half of wafer",
        "causes": [
            "Asymmetric gas flow",
            "Wafer tilt during processing",
            "Half-wafer contamination",
            "Directional process issue",
        ],
    },
}

# Defect types
DEFECT_TYPES = [
    "particle",
    "scratch",
    "residue",
    "stain",
    "pit",
    "bump",
    "crack",
    "chipping",
    "delamination",
    "void",
    "discoloration",
    "contamination",
]

# Process steps where defects occur
PROCESS_STEPS = [
    "Photolithography",
    "Etching",
    "Deposition (CVD/PVD)",
    "Chemical Mechanical Planarization (CMP)",
    "Ion Implantation",
    "Diffusion",
    "Cleaning",
    "Inspection",
    "Wafer Handling",
    "Packaging",
]

# Severity levels
SEVERITY_LEVELS = ["Critical", "High", "Medium", "Low"]


def generate_wafer_defect_example(pattern_key: str, pattern_info: Dict) -> Dict:
    """Generate a single training example for a wafer defect pattern."""
    
    # Select random attributes
    defect_type = random.choice(DEFECT_TYPES)
    process_step = random.choice(PROCESS_STEPS)
    root_cause = random.choice(pattern_info["causes"])
    severity = random.choice(SEVERITY_LEVELS)
    
    # Generate defect count based on pattern
    if pattern_key == "random":
        defect_count = random.randint(5, 50)
    elif pattern_key in ["center", "cluster"]:
        defect_count = random.randint(10, 100)
    elif pattern_key == "scratch":
        defect_count = random.randint(20, 200)
    else:
        defect_count = random.randint(15, 80)
    
    # Generate wafer coordinates (300mm wafer)
    wafer_diameter = 300  # mm
    
    # Create input description
    input_text = f"""Wafer map shows {pattern_info['name'].lower()} with {defect_count} defects detected. 
Pattern: {pattern_info['description']}. 
Defect type: {defect_type}. 
Wafer diameter: {wafer_diameter}mm. 
Process step: {process_step}. 
Defects appear as {defect_type} on inspection."""
    
    # Generate remediation steps based on pattern and cause
    remediation_steps = generate_remediation_steps(pattern_key, root_cause, process_step)
    
    # Generate safety warnings
    safety_warnings = generate_safety_warnings(severity, defect_type, pattern_key)
    
    # Create output
    output = {
        "defect_type": f"{pattern_info['name']} - {defect_type.title()}",
        "pattern": pattern_key,
        "root_cause": root_cause,
        "severity": severity,
        "defect_count": defect_count,
        "process_step": process_step,
        "remediation": remediation_steps,
        "safety_warnings": safety_warnings,
        "when_to_escalate": generate_escalation_criteria(severity, pattern_key),
    }
    
    return {
        "instruction": "Analyze the following wafer map defect pattern and identify the root cause.",
        "input": input_text,
        "output": output,
    }


def generate_remediation_steps(pattern: str, root_cause: str, process_step: str) -> List[str]:
    """Generate remediation steps based on defect pattern."""
    
    base_steps = [
        f"Immediately quarantine affected wafer lot",
        f"Review {process_step} process parameters for deviations",
        f"Inspect equipment for signs of malfunction or contamination",
    ]
    
    pattern_specific = {
        "center": [
            "Check chuck temperature uniformity and calibration",
            "Verify center gas flow rates and distribution",
            "Inspect wafer center contact points for damage",
            "Recalibrate center alignment system",
        ],
        "edge": [
            "Inspect edge bead removal (EBR) process",
            "Check wafer edge handling equipment for damage",
            "Verify edge exclusion zone settings",
            "Replace damaged edge handling components",
        ],
        "scratch": [
            "Identify and remove particle source from handling path",
            "Inspect all robotic arms and handling equipment",
            "Replace damaged CMP pad if applicable",
            "Clean and inspect wafer cassettes",
        ],
        "ring": [
            "Clean process chamber and remove ring deposits",
            "Verify temperature uniformity across wafer",
            "Check gas flow distribution pattern",
            "Adjust spin coating parameters",
        ],
        "random": [
            "Perform cleanroom particle count analysis",
            "Check HVAC and filtration systems",
            "Inspect chemical purity and storage",
            "Review personnel gowning procedures",
        ],
        "cluster": [
            "Identify and eliminate local contamination source",
            "Check for localized equipment malfunction",
            "Verify process uniformity in affected region",
            "Inspect wafer handling for local damage",
        ],
        "zone": [
            "Balance multi-zone process parameters",
            "Verify gas distribution symmetry",
            "Check temperature zone calibration",
            "Inspect zone-specific equipment components",
        ],
        "half_wafer": [
            "Check for asymmetric gas flow patterns",
            "Verify wafer leveling and tilt",
            "Inspect for directional contamination source",
            "Recalibrate process chamber symmetry",
        ],
    }
    
    steps = base_steps + pattern_specific.get(pattern, [])
    steps.append(f"Implement 100% inspection for next 3 lots")
    steps.append(f"Document findings and update process control plan")
    
    return steps


def generate_safety_warnings(severity: str, defect_type: str, pattern: str) -> List[str]:
    """Generate safety warnings based on defect characteristics."""
    
    warnings = []
    
    if severity in ["Critical", "High"]:
        warnings.append(f"High severity {defect_type} defects can cause device failure")
        warnings.append("Do not proceed to next process step without engineering approval")
    
    if pattern in ["scratch", "crack"]:
        warnings.append("Mechanical damage can propagate during subsequent processing")
        warnings.append("Scratched/cracked wafers pose contamination risk to equipment")
    
    if pattern == "contamination":
        warnings.append("Contamination can spread to other wafers in same equipment")
        warnings.append("Immediate equipment cleaning required before processing more wafers")
    
    if defect_type in ["particle", "contamination", "residue"]:
        warnings.append("Particulate defects can cause yield loss in multiple layers")
    
    warnings.append("Pattern indicates systematic issue requiring immediate investigation")
    
    return warnings


def generate_escalation_criteria(severity: str, pattern: str) -> str:
    """Generate escalation criteria."""
    
    criteria = []
    
    if severity == "Critical":
        criteria.append("Immediate escalation required")
    
    if pattern in ["center", "edge", "ring", "zone", "half_wafer"]:
        criteria.append("Systematic pattern indicates equipment or process issue")
    
    criteria.append("Escalate if defect count exceeds control limits")
    criteria.append("Escalate if pattern repeats in subsequent lots")
    criteria.append("Escalate if root cause cannot be identified within 4 hours")
    
    return " | ".join(criteria)


def main():
    """Generate wafer defect training data."""
    parser = argparse.ArgumentParser(
        description="Generate synthetic wafer defect training data"
    )
    parser.add_argument(
        "--count",
        type=int,
        default=100,
        help="Number of training examples to generate (default: 100)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/training/wafer_defect_training_data.jsonl",
        help="Output file path (default: data/training/wafer_defect_training_data.jsonl)",
    )
    parser.add_argument(
        "--append",
        action="store_true",
        help="Append to existing file instead of overwriting",
    )
    
    args = parser.parse_args()
    
    logger.info("=" * 80)
    logger.info("Wafer Defect Training Data Generator")
    logger.info("=" * 80)
    logger.info(f"Generating {args.count} training examples...")
    logger.info(f"Output file: {args.output}")
    logger.info("")
    
    # Generate examples
    examples = []
    pattern_keys = list(WAFER_DEFECT_PATTERNS.keys())
    
    for i in range(args.count):
        # Cycle through patterns to ensure balanced dataset
        pattern_key = pattern_keys[i % len(pattern_keys)]
        pattern_info = WAFER_DEFECT_PATTERNS[pattern_key]
        
        example = generate_wafer_defect_example(pattern_key, pattern_info)
        examples.append(example)
        
        if (i + 1) % 10 == 0:
            logger.info(f"Generated {i + 1}/{args.count} examples...")
    
    # Save to file
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    mode = "a" if args.append else "w"
    with open(output_path, mode, encoding="utf-8") as f:
        for example in examples:
            f.write(json.dumps(example) + "\n")
    
    logger.success("=" * 80)
    logger.success(f"Successfully generated {len(examples)} training examples!")
    logger.success(f"Saved to: {output_path}")
    logger.success("=" * 80)
    
    # Print statistics
    logger.info("\nDataset Statistics:")
    logger.info(f"  Total examples: {len(examples)}")
    
    # Count by pattern
    pattern_counts = {}
    for example in examples:
        pattern = example["output"]["pattern"]
        pattern_counts[pattern] = pattern_counts.get(pattern, 0) + 1
    
    logger.info("\n  Examples per pattern:")
    for pattern, count in sorted(pattern_counts.items()):
        logger.info(f"    {pattern}: {count}")
    
    logger.info("\nNext steps:")
    logger.info("1. Review the generated data: notepad " + str(output_path))
    logger.info("2. Run fine-tuning: python scripts\\finetune_llama.py")
    logger.info("3. Or combine with existing data and fine-tune")


if __name__ == "__main__":
    main()
