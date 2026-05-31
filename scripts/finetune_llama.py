"""
scripts/finetune_llama.py
──────────────────────────
Fine-tune Llama 3.1 8B using QLoRA for defect diagnosis.

This script:
1. Loads Llama 3.1 8B in 4-bit quantization
2. Applies LoRA adapters for efficient fine-tuning
3. Trains on defect diagnosis dataset
4. Saves the fine-tuned adapter weights
5. Merges adapters with base model (optional)

Hardware Requirements:
- GPU: 8GB+ VRAM (RTX 4060 is perfect!)
- RAM: 16GB+ system RAM
- Storage: 10GB for model + adapters

Training Time:
- ~30-60 minutes on RTX 4060 for 100 examples
- ~2-4 hours for 1000+ examples
"""

import json
import os
import sys
from pathlib import Path

import torch
from datasets import Dataset
from loguru import logger
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    Trainer,
    TrainingArguments,
    DataCollatorForLanguageModeling,
)

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# Model configuration
MODEL_NAME = "meta-llama/Meta-Llama-3.1-8B-Instruct"  # Hugging Face model
LOCAL_MODEL_PATH = None  # Set to local path if you have the model downloaded

# Training data
# Use wafer defect data if available, otherwise use sample data
WAFER_DATA_PATH = ROOT / "data" / "training" / "wafer_defect_training_data.jsonl"
SAMPLE_DATA_PATH = ROOT / "data" / "training" / "sample_training_data.jsonl"

if WAFER_DATA_PATH.exists():
    TRAINING_DATA_PATH = WAFER_DATA_PATH
    logger.info("Using wafer defect training data")
else:
    TRAINING_DATA_PATH = SAMPLE_DATA_PATH
    logger.info("Using sample training data (run GENERATE_WAFER_DATA.bat to create wafer data)")

# Output paths
OUTPUT_DIR = ROOT / "data" / "models" / "llama-3.1-8b-defect-lora"
MERGED_MODEL_DIR = ROOT / "data" / "models" / "llama-3.1-8b-defect-merged"

# QLoRA configuration
LORA_R = 16  # LoRA rank (higher = more parameters, better quality, slower)
LORA_ALPHA = 32  # LoRA scaling factor
LORA_DROPOUT = 0.05  # Dropout for LoRA layers
TARGET_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]

# Training hyperparameters
BATCH_SIZE = 1  # Per device batch size (increase if you have more VRAM)
GRADIENT_ACCUMULATION_STEPS = 4  # Effective batch size = 1 * 4 = 4
LEARNING_RATE = 2e-4  # Learning rate for AdamW
NUM_EPOCHS = 3  # Number of training epochs
MAX_SEQ_LENGTH = 2048  # Maximum sequence length
WARMUP_STEPS = 10  # Warmup steps for learning rate scheduler
LOGGING_STEPS = 5  # Log every N steps
SAVE_STEPS = 50  # Save checkpoint every N steps

# 4-bit quantization config
USE_4BIT = True  # Use 4-bit quantization (QLoRA)
BNB_4BIT_COMPUTE_DTYPE = "float16"  # Compute dtype for 4-bit
BNB_4BIT_QUANT_TYPE = "nf4"  # Quantization type (nf4 or fp4)
USE_NESTED_QUANT = True  # Use nested quantization


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Data Loading and Formatting
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def load_training_data(file_path: Path) -> Dataset:
    """Load training data from JSONL file and format for instruction tuning."""
    logger.info(f"Loading training data from: {file_path}")
    
    data = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            data.append(json.loads(line))
    
    logger.info(f"Loaded {len(data)} training examples")
    
    # Format data for instruction tuning
    formatted_data = []
    for item in data:
        # Format output as JSON string
        output_json = json.dumps(item["output"], indent=2)
        
        # Create instruction-following format
        text = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are an expert defect diagnostic engineer specializing in semiconductor manufacturing. Analyze defect symptoms and provide detailed root cause analysis with remediation steps.<|eot_id|><|start_header_id|>user<|end_header_id|>

{item['instruction']}

Defect Symptoms: {item['input']}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

{output_json}<|eot_id|>"""
        
        formatted_data.append({"text": text})
    
    # Convert to Hugging Face Dataset
    dataset = Dataset.from_list(formatted_data)
    logger.success(f"Formatted {len(dataset)} examples for training")
    
    return dataset


def tokenize_function(examples, tokenizer):
    """Tokenize the text data."""
    return tokenizer(
        examples["text"],
        truncation=True,
        max_length=MAX_SEQ_LENGTH,
        padding="max_length",
    )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Model Loading
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def load_model_and_tokenizer():
    """Load Llama 3.1 model with 4-bit quantization and tokenizer."""
    logger.info("Loading model and tokenizer...")
    
    # Configure 4-bit quantization
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=USE_4BIT,
        bnb_4bit_quant_type=BNB_4BIT_QUANT_TYPE,
        bnb_4bit_compute_dtype=getattr(torch, BNB_4BIT_COMPUTE_DTYPE),
        bnb_4bit_use_double_quant=USE_NESTED_QUANT,
    )
    
    # Load model
    model_path = LOCAL_MODEL_PATH or MODEL_NAME
    logger.info(f"Loading model from: {model_path}")
    
    model = AutoModelForCausalLM.from_pretrained(
        model_path,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        torch_dtype=torch.float16,
    )
    
    # Disable cache for training
    model.config.use_cache = False
    model.config.pretraining_tp = 1
    
    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(
        model_path,
        trust_remote_code=True,
    )
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    
    logger.success("Model and tokenizer loaded successfully")
    logger.info(f"Model size: {model.get_memory_footprint() / 1e9:.2f} GB")
    
    return model, tokenizer


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# LoRA Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def setup_lora(model):
    """Configure and apply LoRA adapters to the model."""
    logger.info("Setting up LoRA adapters...")
    
    # Prepare model for k-bit training
    model = prepare_model_for_kbit_training(model)
    
    # Configure LoRA
    lora_config = LoraConfig(
        r=LORA_R,
        lora_alpha=LORA_ALPHA,
        target_modules=TARGET_MODULES,
        lora_dropout=LORA_DROPOUT,
        bias="none",
        task_type="CAUSAL_LM",
    )
    
    # Apply LoRA
    model = get_peft_model(model, lora_config)
    
    # Print trainable parameters
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    trainable_percent = 100 * trainable_params / total_params
    
    logger.success(f"LoRA adapters applied successfully")
    logger.info(f"Trainable parameters: {trainable_params:,} ({trainable_percent:.2f}%)")
    logger.info(f"Total parameters: {total_params:,}")
    
    return model


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Training
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def train_model(model, tokenizer, dataset):
    """Train the model using Trainer."""
    logger.info("Starting training...")
    
    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Tokenize dataset
    logger.info("Tokenizing dataset...")
    tokenized_dataset = dataset.map(
        lambda examples: tokenize_function(examples, tokenizer),
        batched=True,
        remove_columns=dataset.column_names,
    )
    
    # Data collator
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False,
    )
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR),
        num_train_epochs=NUM_EPOCHS,
        per_device_train_batch_size=BATCH_SIZE,
        gradient_accumulation_steps=GRADIENT_ACCUMULATION_STEPS,
        learning_rate=LEARNING_RATE,
        warmup_steps=WARMUP_STEPS,
        logging_steps=LOGGING_STEPS,
        save_steps=SAVE_STEPS,
        save_total_limit=3,
        fp16=True,
        optim="paged_adamw_8bit",
        lr_scheduler_type="cosine",
        gradient_checkpointing=True,
        report_to="tensorboard",
        logging_dir=str(OUTPUT_DIR / "logs"),
    )
    
    # Initialize trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
        data_collator=data_collator,
    )
    
    # Train
    logger.info("Training started...")
    trainer.train()
    
    # Save final model
    logger.info("Saving final model...")
    trainer.save_model(str(OUTPUT_DIR))
    tokenizer.save_pretrained(str(OUTPUT_DIR))
    
    logger.success(f"Training complete! Model saved to: {OUTPUT_DIR}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Model Merging (Optional)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def merge_and_save(merge: bool = False):
    """Merge LoRA adapters with base model and save (optional)."""
    if not merge:
        logger.info("Skipping model merging (use --merge flag to merge)")
        return
    
    logger.info("Merging LoRA adapters with base model...")
    
    from peft import PeftModel
    
    # Load base model
    base_model = AutoModelForCausalLM.from_pretrained(
        LOCAL_MODEL_PATH or MODEL_NAME,
        device_map="auto",
        torch_dtype=torch.float16,
    )
    
    # Load LoRA adapters
    model = PeftModel.from_pretrained(base_model, str(OUTPUT_DIR))
    
    # Merge
    model = model.merge_and_unload()
    
    # Save merged model
    MERGED_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(MERGED_MODEL_DIR))
    
    # Save tokenizer
    tokenizer = AutoTokenizer.from_pretrained(str(OUTPUT_DIR))
    tokenizer.save_pretrained(str(MERGED_MODEL_DIR))
    
    logger.success(f"Merged model saved to: {MERGED_MODEL_DIR}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Main
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def main():
    """Main fine-tuning pipeline."""
    logger.info("=" * 80)
    logger.info("Llama 3.1 8B Fine-Tuning with QLoRA")
    logger.info("Defect Diagnostic Engine")
    logger.info("=" * 80)
    
    # Check CUDA availability
    if not torch.cuda.is_available():
        logger.error("CUDA not available! GPU is required for fine-tuning.")
        return
    
    logger.info(f"GPU: {torch.cuda.get_device_name(0)}")
    logger.info(f"CUDA Version: {torch.version.cuda}")
    logger.info(f"PyTorch Version: {torch.__version__}")
    
    # Load data
    dataset = load_training_data(TRAINING_DATA_PATH)
    
    # Load model and tokenizer
    model, tokenizer = load_model_and_tokenizer()
    
    # Setup LoRA
    model = setup_lora(model)
    
    # Train
    train_model(model, tokenizer, dataset)
    
    # Optionally merge adapters with base model
    merge = "--merge" in sys.argv
    merge_and_save(merge)
    
    logger.success("=" * 80)
    logger.success("Fine-tuning complete!")
    logger.success("=" * 80)
    logger.info(f"LoRA adapters saved to: {OUTPUT_DIR}")
    if merge:
        logger.info(f"Merged model saved to: {MERGED_MODEL_DIR}")
    logger.info("\nNext steps:")
    logger.info("1. Test the fine-tuned model with: python scripts/test_finetuned_model.py")
    logger.info("2. Update .env to use the fine-tuned model")
    logger.info("3. Restart the application")


if __name__ == "__main__":
    main()
