"""
scripts/test_finetuned_model.py
────────────────────────────────
Test the fine-tuned Llama 3.1 model on defect diagnosis tasks.
"""

import json
import sys
from pathlib import Path

import torch
from loguru import logger
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Model paths
LORA_ADAPTER_PATH = ROOT / "data" / "models" / "llama-3.1-8b-defect-lora"
BASE_MODEL_NAME = "meta-llama/Meta-Llama-3.1-8B-Instruct"

# Test cases
TEST_CASES = [
    {
        "name": "Corrosion Test",
        "input": "Wafer surface shows brown discoloration with small circular pits. Defect appeared after storage. Material is silicon with aluminum metallization.",
    },
    {
        "name": "Scratch Test",
        "input": "Linear marks visible on wafer surface, approximately 50 microns wide and 2-3 microns deep. Observed after CMP process.",
    },
    {
        "name": "Crack Test",
        "input": "Hairline crack observed in die corner extending 200 microns from edge. Crack appears after die saw operation.",
    },
]


def load_finetuned_model():
    """Load the fine-tuned model with LoRA adapters."""
    logger.info("Loading fine-tuned model...")
    
    # Load base model
    logger.info(f"Loading base model: {BASE_MODEL_NAME}")
    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL_NAME,
        device_map="auto",
        torch_dtype=torch.float16,
    )
    
    # Load LoRA adapters
    logger.info(f"Loading LoRA adapters from: {LORA_ADAPTER_PATH}")
    model = PeftModel.from_pretrained(base_model, str(LORA_ADAPTER_PATH))
    
    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(str(LORA_ADAPTER_PATH))
    
    logger.success("Model loaded successfully")
    return model, tokenizer


def generate_diagnosis(model, tokenizer, symptoms: str) -> str:
    """Generate defect diagnosis for given symptoms."""
    
    # Format prompt
    prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are an expert defect diagnostic engineer specializing in semiconductor manufacturing. Analyze defect symptoms and provide detailed root cause analysis with remediation steps.<|eot_id|><|start_header_id|>user<|end_header_id|>

Analyze the following defect symptoms and identify the root cause.

Defect Symptoms: {symptoms}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

"""
    
    # Tokenize
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    
    # Generate
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=512,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
        )
    
    # Decode
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    # Extract assistant response
    if "<|start_header_id|>assistant<|end_header_id|>" in response:
        response = response.split("<|start_header_id|>assistant<|end_header_id|>")[-1].strip()
    
    return response


def main():
    """Test the fine-tuned model."""
    logger.info("=" * 80)
    logger.info("Testing Fine-Tuned Llama 3.1 Model")
    logger.info("=" * 80)
    
    # Check if model exists
    if not LORA_ADAPTER_PATH.exists():
        logger.error(f"Fine-tuned model not found at: {LORA_ADAPTER_PATH}")
        logger.error("Please run: python scripts/finetune_llama.py")
        return
    
    # Load model
    model, tokenizer = load_finetuned_model()
    
    # Run test cases
    for i, test_case in enumerate(TEST_CASES, 1):
        logger.info(f"\n{'=' * 80}")
        logger.info(f"Test Case {i}: {test_case['name']}")
        logger.info(f"{'=' * 80}")
        logger.info(f"Input: {test_case['input']}")
        logger.info(f"\n{'─' * 80}")
        logger.info("Generating diagnosis...")
        
        diagnosis = generate_diagnosis(model, tokenizer, test_case['input'])
        
        logger.info(f"\n{'─' * 80}")
        logger.info("Generated Diagnosis:")
        logger.info(f"{'─' * 80}")
        print(diagnosis)
        logger.info(f"{'─' * 80}\n")
    
    logger.success("=" * 80)
    logger.success("Testing complete!")
    logger.success("=" * 80)


if __name__ == "__main__":
    main()
