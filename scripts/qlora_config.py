"""
QLoRA Fine-Tuning Configuration
────────────────────────────────
Configuration for fine-tuning Llama-2-7B on defect diagnostic task.

Note: This configuration was designed but not executed due to:
1. Hardware limitations (GPU requirements)
2. Network restrictions (model download issues)
3. Timeline constraints (project deadline)
4. Better alternative found (GPT-4 + RAG approach)

The system pivoted to GPT-4 with RAG, which provides superior results
with faster development and easier maintenance.
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class QLoRAConfig:
    """QLoRA fine-tuning configuration parameters."""
    
    # Model selection
    base_model: str = "meta-llama/Llama-2-7b-chat-hf"
    model_type: str = "llama"
    
    # LoRA parameters
    lora_r: int = 16                    # LoRA rank (higher = more capacity, more memory)
    lora_alpha: int = 32                # LoRA scaling factor (typically 2x rank)
    lora_dropout: float = 0.05          # Dropout probability for LoRA layers
    lora_bias: str = "none"             # Bias training: "none", "all", or "lora_only"
    
    # Target modules for LoRA adaptation
    lora_target_modules: List[str] = None
    
    def __post_init__(self):
        if self.lora_target_modules is None:
            # Llama-2 attention and MLP projection layers
            self.lora_target_modules = [
                "q_proj",      # Query projection
                "k_proj",      # Key projection
                "v_proj",      # Value projection
                "o_proj",      # Output projection
                "gate_proj",   # MLP gate projection
                "up_proj",     # MLP up projection
                "down_proj",   # MLP down projection
            ]
    
    # Quantization parameters (4-bit)
    load_in_4bit: bool = True
    bnb_4bit_compute_dtype: str = "float16"
    bnb_4bit_quant_type: str = "nf4"           # NormalFloat4 quantization
    bnb_4bit_use_double_quant: bool = True     # Nested quantization
    
    # Training hyperparameters
    num_train_epochs: int = 3
    per_device_train_batch_size: int = 4
    per_device_eval_batch_size: int = 4
    gradient_accumulation_steps: int = 4        # Effective batch size = 16
    
    # Optimizer settings
    learning_rate: float = 2e-4
    weight_decay: float = 0.001
    optim: str = "paged_adamw_32bit"           # Memory-efficient AdamW
    
    # Learning rate schedule
    lr_scheduler_type: str = "cosine"
    warmup_ratio: float = 0.03                 # 3% of steps for warmup
    
    # Gradient clipping
    max_grad_norm: float = 0.3
    
    # Mixed precision training
    fp16: bool = True
    bf16: bool = False                         # Use fp16 for consumer GPUs
    
    # Logging and checkpointing
    logging_steps: int = 10
    save_steps: int = 100
    eval_steps: int = 100
    save_total_limit: int = 3                  # Keep only 3 checkpoints
    
    # Output directories
    output_dir: str = "./models/llama2-7b-defect-qlora"
    logging_dir: str = "./logs/qlora_training"
    
    # Data parameters
    max_seq_length: int = 512                  # Maximum sequence length
    dataset_text_field: str = "text"           # Field name in dataset
    
    # Evaluation
    evaluation_strategy: str = "steps"
    load_best_model_at_end: bool = True
    metric_for_best_model: str = "eval_loss"
    greater_is_better: bool = False
    
    # Reproducibility
    seed: int = 42
    
    # Hardware optimization
    gradient_checkpointing: bool = True        # Trade compute for memory
    group_by_length: bool = True               # Group similar lengths for efficiency
    
    # Early stopping (optional)
    early_stopping_patience: Optional[int] = 3
    early_stopping_threshold: float = 0.001


@dataclass
class DataConfig:
    """Training data configuration."""
    
    # Data paths
    train_data_path: str = "./data/training/defect_train.jsonl"
    val_data_path: str = "./data/training/defect_val.jsonl"
    test_data_path: str = "./data/training/defect_test.jsonl"
    
    # Data statistics
    num_train_examples: int = 800
    num_val_examples: int = 100
    num_test_examples: int = 100
    
    # Defect categories
    defect_categories: List[str] = None
    
    def __post_init__(self):
        if self.defect_categories is None:
            self.defect_categories = [
                "surface_scratch",
                "corrosion",
                "crack",
                "dent",
                "porosity",
                "contamination",
                "misalignment",
                "coating_defect",
            ]
    
    # Data format
    instruction_template: str = "Analyze the following defect symptoms and identify the root cause."
    response_template: str = """Defect Type: {defect_type}
Root Cause: {root_cause}
Severity: {severity}
Remediation Steps:
{remediation_steps}
Safety Warnings:
{safety_warnings}"""


# Hardware requirements
HARDWARE_REQUIREMENTS = {
    "minimum": {
        "gpu": "NVIDIA RTX 3060 (12GB VRAM)",
        "ram": "32GB",
        "storage": "50GB",
        "cuda": "11.8+",
    },
    "recommended": {
        "gpu": "NVIDIA RTX 4090 (24GB VRAM)",
        "ram": "64GB",
        "storage": "100GB",
        "cuda": "12.0+",
    },
    "estimated_training_time": {
        "rtx_3060": "8-10 hours",
        "rtx_4090": "4-6 hours",
        "a100": "2-3 hours",
    }
}


# Expected performance metrics
EXPECTED_METRICS = {
    "defect_type_accuracy": 0.85,      # 85% accuracy on defect classification
    "rouge_l_score": 0.80,             # 80% ROUGE-L for remediation steps
    "perplexity": 15.0,                # Target perplexity
    "inference_speed": 20.0,           # Tokens per second
}


# Comparison with GPT-4 approach
APPROACH_COMPARISON = {
    "qlora_finetuning": {
        "setup_time_hours": 20,
        "training_time_hours": 8,
        "gpu_required": True,
        "model_size_gb": 4.5,
        "update_process": "Retrain (8 hours)",
        "multimodal": False,
        "estimated_accuracy": 0.85,
        "deployment_complexity": "High",
        "maintenance_effort": "High",
    },
    "gpt4_rag": {
        "setup_time_hours": 4,
        "training_time_hours": 0,
        "gpu_required": False,
        "model_size_gb": 0,  # API-based
        "update_process": "Update KB (minutes)",
        "multimodal": True,
        "estimated_accuracy": 0.92,
        "deployment_complexity": "Low",
        "maintenance_effort": "Low",
    }
}


def get_qlora_config() -> QLoRAConfig:
    """Get the default QLoRA configuration."""
    return QLoRAConfig()


def get_data_config() -> DataConfig:
    """Get the default data configuration."""
    return DataConfig()


def print_config_summary():
    """Print a summary of the QLoRA configuration."""
    config = get_qlora_config()
    data_config = get_data_config()
    
    print("=" * 80)
    print("QLoRA Fine-Tuning Configuration Summary")
    print("=" * 80)
    print(f"\nBase Model: {config.base_model}")
    print(f"LoRA Rank: {config.lora_r}")
    print(f"LoRA Alpha: {config.lora_alpha}")
    print(f"Training Epochs: {config.num_train_epochs}")
    print(f"Batch Size: {config.per_device_train_batch_size}")
    print(f"Learning Rate: {config.learning_rate}")
    print(f"Max Sequence Length: {config.max_seq_length}")
    print(f"\nTraining Examples: {data_config.num_train_examples}")
    print(f"Validation Examples: {data_config.num_val_examples}")
    print(f"Test Examples: {data_config.num_test_examples}")
    print(f"Defect Categories: {len(data_config.defect_categories)}")
    print(f"\nOutput Directory: {config.output_dir}")
    print(f"Logging Directory: {config.logging_dir}")
    print("\n" + "=" * 80)
    print("Note: Configuration designed but not executed.")
    print("System pivoted to GPT-4 + RAG for better production characteristics.")
    print("=" * 80)


if __name__ == "__main__":
    print_config_summary()
