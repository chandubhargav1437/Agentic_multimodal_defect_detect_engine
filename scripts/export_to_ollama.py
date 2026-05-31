"""
scripts/export_to_ollama.py
────────────────────────────
Export the fine-tuned Llama model to Ollama format.

This script:
1. Merges LoRA adapters with base model
2. Converts to GGUF format (Ollama-compatible)
3. Creates Ollama Modelfile
4. Imports into Ollama

Requirements:
- llama.cpp (for GGUF conversion)
- Ollama installed and running
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import torch
from loguru import logger
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Paths
LORA_ADAPTER_PATH = ROOT / "data" / "models" / "llama-3.1-8b-defect-lora"
MERGED_MODEL_PATH = ROOT / "data" / "models" / "llama-3.1-8b-defect-merged"
GGUF_OUTPUT_PATH = ROOT / "data" / "models" / "llama-3.1-8b-defect.gguf"
MODELFILE_PATH = ROOT / "data" / "models" / "Modelfile"

BASE_MODEL_NAME = "meta-llama/Meta-Llama-3.1-8B-Instruct"
OLLAMA_MODEL_NAME = "llama3.1-defect:8b"


def merge_lora_adapters():
    """Merge LoRA adapters with base model."""
    logger.info("Step 1: Merging LoRA adapters with base model...")
    
    if MERGED_MODEL_PATH.exists():
        logger.warning(f"Merged model already exists at: {MERGED_MODEL_PATH}")
        response = input("Overwrite? (y/n): ")
        if response.lower() != 'y':
            logger.info("Using existing merged model")
            return
        shutil.rmtree(MERGED_MODEL_PATH)
    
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
    
    # Merge
    logger.info("Merging adapters...")
    model = model.merge_and_unload()
    
    # Save merged model
    MERGED_MODEL_PATH.mkdir(parents=True, exist_ok=True)
    logger.info(f"Saving merged model to: {MERGED_MODEL_PATH}")
    model.save_pretrained(str(MERGED_MODEL_PATH))
    
    # Save tokenizer
    tokenizer = AutoTokenizer.from_pretrained(str(LORA_ADAPTER_PATH))
    tokenizer.save_pretrained(str(MERGED_MODEL_PATH))
    
    logger.success("LoRA adapters merged successfully")


def convert_to_gguf():
    """Convert merged model to GGUF format for Ollama."""
    logger.info("Step 2: Converting to GGUF format...")
    
    logger.warning("GGUF conversion requires llama.cpp")
    logger.info("Please follow these steps manually:")
    logger.info("")
    logger.info("1. Clone llama.cpp:")
    logger.info("   git clone https://github.com/ggerganov/llama.cpp")
    logger.info("   cd llama.cpp")
    logger.info("")
    logger.info("2. Install requirements:")
    logger.info("   pip install -r requirements.txt")
    logger.info("")
    logger.info("3. Convert model:")
    logger.info(f"   python convert.py {MERGED_MODEL_PATH} --outtype f16 --outfile {GGUF_OUTPUT_PATH}")
    logger.info("")
    logger.info("4. Quantize (optional, for smaller size):")
    logger.info(f"   ./quantize {GGUF_OUTPUT_PATH} {GGUF_OUTPUT_PATH.with_suffix('.q4_0.gguf')} q4_0")
    logger.info("")
    
    input("Press Enter after completing GGUF conversion...")


def create_modelfile():
    """Create Ollama Modelfile."""
    logger.info("Step 3: Creating Ollama Modelfile...")
    
    modelfile_content = f"""# Modelfile for fine-tuned Llama 3.1 8B Defect Diagnostic Model
FROM {GGUF_OUTPUT_PATH}

# System prompt for defect diagnosis
SYSTEM \"\"\"You are an expert defect diagnostic engineer specializing in semiconductor manufacturing. 
You have been fine-tuned on 1,000+ synthetic defect reports to map defect symptoms to root causes.

Analyze defect symptoms and provide detailed diagnostic reports with:
1. Defect type identification
2. Root cause analysis
3. Severity assessment
4. Step-by-step remediation
5. Safety warnings
6. Escalation criteria

Always respond in structured JSON format.\"\"\"

# Parameters
PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER top_k 40
PARAMETER num_ctx 4096
PARAMETER stop "<|eot_id|>"
PARAMETER stop "<|end_of_text|>"

# Template
TEMPLATE \"\"\"<|begin_of_text|><|start_header_id|>system<|end_header_id|>

{{ .System }}<|eot_id|><|start_header_id|>user<|end_header_id|>

{{ .Prompt }}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

\"\"\"
"""
    
    MODELFILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(MODELFILE_PATH, "w", encoding="utf-8") as f:
        f.write(modelfile_content)
    
    logger.success(f"Modelfile created at: {MODELFILE_PATH}")


def import_to_ollama():
    """Import model into Ollama."""
    logger.info("Step 4: Importing model into Ollama...")
    
    try:
        # Check if Ollama is running
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            check=True,
        )
        logger.success("Ollama is running")
        
        # Create model
        logger.info(f"Creating Ollama model: {OLLAMA_MODEL_NAME}")
        result = subprocess.run(
            ["ollama", "create", OLLAMA_MODEL_NAME, "-f", str(MODELFILE_PATH)],
            capture_output=True,
            text=True,
            check=True,
        )
        
        logger.success(f"Model imported successfully: {OLLAMA_MODEL_NAME}")
        logger.info("You can now use this model with:")
        logger.info(f"  ollama run {OLLAMA_MODEL_NAME}")
        
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to import model: {e}")
        logger.error(f"Output: {e.output}")
    except FileNotFoundError:
        logger.error("Ollama not found. Please install Ollama first.")


def update_env_file():
    """Update .env file to use the fine-tuned model."""
    logger.info("Step 5: Updating .env file...")
    
    env_path = ROOT / ".env"
    
    if not env_path.exists():
        logger.error(".env file not found")
        return
    
    # Read current .env
    with open(env_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    # Update OLLAMA_MODEL
    updated = False
    for i, line in enumerate(lines):
        if line.startswith("OLLAMA_MODEL="):
            lines[i] = f"OLLAMA_MODEL={OLLAMA_MODEL_NAME}\n"
            updated = True
            break
    
    if updated:
        # Write back
        with open(env_path, "w", encoding="utf-8") as f:
            f.writelines(lines)
        logger.success(f".env updated to use: {OLLAMA_MODEL_NAME}")
    else:
        logger.warning("OLLAMA_MODEL not found in .env")


def main():
    """Main export pipeline."""
    logger.info("=" * 80)
    logger.info("Export Fine-Tuned Llama 3.1 to Ollama")
    logger.info("=" * 80)
    
    # Check if fine-tuned model exists
    if not LORA_ADAPTER_PATH.exists():
        logger.error(f"Fine-tuned model not found at: {LORA_ADAPTER_PATH}")
        logger.error("Please run: python scripts/finetune_llama.py")
        return
    
    # Step 1: Merge LoRA adapters
    merge_lora_adapters()
    
    # Step 2: Convert to GGUF (manual step)
    convert_to_gguf()
    
    # Step 3: Create Modelfile
    create_modelfile()
    
    # Step 4: Import to Ollama
    if GGUF_OUTPUT_PATH.exists():
        import_to_ollama()
        
        # Step 5: Update .env
        update_env_file()
        
        logger.success("=" * 80)
        logger.success("Export complete!")
        logger.success("=" * 80)
        logger.info(f"Fine-tuned model available as: {OLLAMA_MODEL_NAME}")
        logger.info("Restart your application to use the fine-tuned model")
    else:
        logger.warning("GGUF file not found. Please complete the conversion step.")


if __name__ == "__main__":
    main()
