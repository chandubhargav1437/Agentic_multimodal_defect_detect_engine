# 🔥 Fine-Tuning Llama 3.1 for Defect Diagnosis

## 📋 Overview

This guide walks you through fine-tuning Llama 3.1 8B using **QLoRA** (Quantized Low-Rank Adaptation) for semiconductor defect diagnosis.

---

## 🎯 What You'll Get

After fine-tuning, your model will:
- ✅ Map defect symptoms → root causes → remediation steps
- ✅ Understand semiconductor manufacturing terminology
- ✅ Generate structured diagnostic reports
- ✅ Provide safety warnings and escalation criteria
- ✅ Work completely offline with Ollama

---

## 💻 Hardware Requirements

### Minimum:
- **GPU:** NVIDIA RTX 4060 (8GB VRAM) ✅ **You have this!**
- **RAM:** 16GB system RAM
- **Storage:** 15GB free space
- **OS:** Windows 10/11 with CUDA support

### Recommended:
- **GPU:** RTX 4070+ (12GB+ VRAM)
- **RAM:** 32GB system RAM
- **Storage:** 20GB+ free space

---

## ⏱️ Time Estimates

| Task | Time (RTX 4060) |
|------|-----------------|
| Install dependencies | 10-15 minutes |
| Download base model | 15-20 minutes |
| Fine-tuning (8 examples) | 30-60 minutes |
| Fine-tuning (1000 examples) | 2-4 hours |
| Export to Ollama | 10-15 minutes |
| **Total** | **1-2 hours** (for 8 examples) |

---

## 📦 Step 1: Install Dependencies

### 1.1 Install Fine-Tuning Libraries

```cmd
cd c:\D\MTECH_SEM2\applied_materials\defect_diagnostic_engine
venv\Scripts\activate
pip install -r requirements_finetuning.txt
```

This installs:
- `transformers` - Hugging Face transformers library
- `peft` - Parameter-Efficient Fine-Tuning (LoRA/QLoRA)
- `bitsandbytes` - 4-bit quantization
- `accelerate` - Distributed training
- `trl` - Supervised Fine-Tuning Trainer
- `datasets` - Dataset loading and processing

### 1.2 Verify CUDA Installation

```cmd
python -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0)}')"
```

Expected output:
```
CUDA Available: True
GPU: NVIDIA GeForce RTX 4060 Laptop GPU
```

---

## 🚀 Step 2: Fine-Tune the Model

### 2.1 Run Fine-Tuning Script

```cmd
python scripts\finetune_llama.py
```

### 2.2 What Happens During Fine-Tuning

```
┌─────────────────────────────────────────────────────────────┐
│ 1. Load Base Model (Llama 3.1 8B)                          │
│    • Downloads from Hugging Face (if not cached)           │
│    • Loads in 4-bit quantization (~5GB VRAM)               │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. Apply LoRA Adapters                                      │
│    • Adds trainable adapter layers                          │
│    • Only ~1% of parameters are trainable                   │
│    • Reduces memory and training time                       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. Load Training Data                                       │
│    • 8 examples from sample_training_data.jsonl             │
│    • Formats for instruction tuning                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. Train Model                                              │
│    • 3 epochs over training data                            │
│    • Saves checkpoints every 50 steps                       │
│    • Logs to TensorBoard                                    │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. Save LoRA Adapters                                       │
│    • Saves to data/models/llama-3.1-8b-defect-lora/        │
│    • Only ~100MB (adapters only, not full model)            │
└─────────────────────────────────────────────────────────────┘
```

### 2.3 Monitor Training

Open TensorBoard to monitor training progress:

```cmd
tensorboard --logdir data\models\llama-3.1-8b-defect-lora\logs
```

Then open: http://localhost:6006

---

## 🧪 Step 3: Test the Fine-Tuned Model

### 3.1 Run Test Script

```cmd
python scripts\test_finetuned_model.py
```

### 3.2 Expected Output

The script will test 3 defect scenarios:

**Test 1: Corrosion**
```json
{
  "defect_type": "Corrosion",
  "root_cause": "Moisture exposure during storage...",
  "severity": "Medium",
  "remediation": [
    "Remove surface corrosion using isopropyl alcohol cleaning",
    "Inspect for depth of pitting...",
    ...
  ],
  "safety_warnings": [
    "Pitting corrosion can cause electrical failures..."
  ]
}
```

**Test 2: Scratch**
```json
{
  "defect_type": "Surface Scratch",
  "root_cause": "Abrasive particles embedded in CMP pad...",
  ...
}
```

**Test 3: Crack**
```json
{
  "defect_type": "Crack",
  "root_cause": "Excessive mechanical stress during die singulation...",
  ...
}
```

---

## 📤 Step 4: Export to Ollama

### 4.1 Merge LoRA Adapters (Optional)

To create a standalone model:

```cmd
python scripts\finetune_llama.py --merge
```

This creates a merged model at: `data/models/llama-3.1-8b-defect-merged/`

### 4.2 Convert to GGUF Format

**Option A: Use llama.cpp (Recommended)**

```cmd
# Clone llama.cpp
git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp

# Install requirements
pip install -r requirements.txt

# Convert to GGUF
python convert.py ../defect_diagnostic_engine/data/models/llama-3.1-8b-defect-merged --outtype f16 --outfile ../defect_diagnostic_engine/data/models/llama-3.1-8b-defect.gguf

# Quantize to 4-bit (optional, for smaller size)
./quantize ../defect_diagnostic_engine/data/models/llama-3.1-8b-defect.gguf ../defect_diagnostic_engine/data/models/llama-3.1-8b-defect.q4_0.gguf q4_0
```

**Option B: Use Ollama's built-in conversion**

Ollama can import Hugging Face models directly (experimental):

```cmd
ollama create llama3.1-defect:8b -f data/models/Modelfile
```

### 4.3 Import to Ollama

```cmd
python scripts\export_to_ollama.py
```

This will:
1. Merge LoRA adapters with base model
2. Guide you through GGUF conversion
3. Create Ollama Modelfile
4. Import model into Ollama
5. Update .env to use the fine-tuned model

---

## 🔧 Step 5: Use Fine-Tuned Model in Application

### 5.1 Update .env

The export script automatically updates your `.env`:

```env
OLLAMA_MODEL=llama3.1-defect:8b
```

### 5.2 Restart Application

```cmd
# Stop current application
taskkill /F /PID <pid>

# Start with fine-tuned model
python frontend\app.py
```

### 5.3 Test in UI

1. Open http://127.0.0.1:7860
2. Upload a defect image
3. Click "🚀 Analyze Defect"
4. The fine-tuned model will generate the diagnosis!

---

## 📊 Fine-Tuning Configuration

### Current Settings (in `scripts/finetune_llama.py`):

```python
# LoRA Configuration
LORA_R = 16              # LoRA rank (higher = more parameters)
LORA_ALPHA = 32          # LoRA scaling factor
LORA_DROPOUT = 0.05      # Dropout for regularization

# Training Hyperparameters
BATCH_SIZE = 1           # Per device batch size
GRADIENT_ACCUMULATION_STEPS = 4  # Effective batch size = 4
LEARNING_RATE = 2e-4     # Learning rate
NUM_EPOCHS = 3           # Number of training epochs
MAX_SEQ_LENGTH = 2048    # Maximum sequence length

# Quantization
USE_4BIT = True          # Use 4-bit quantization (QLoRA)
BNB_4BIT_QUANT_TYPE = "nf4"  # NormalFloat 4-bit
```

### Adjusting for Your Hardware:

**If you have more VRAM (12GB+):**
```python
BATCH_SIZE = 2           # Increase batch size
LORA_R = 32              # Increase LoRA rank for better quality
```

**If you have less VRAM (6GB):**
```python
BATCH_SIZE = 1
GRADIENT_ACCUMULATION_STEPS = 8
MAX_SEQ_LENGTH = 1024    # Reduce sequence length
```

---

## 📈 Training Data

### Current Dataset:
- **File:** `data/training/sample_training_data.jsonl`
- **Examples:** 8 (representative samples)
- **Categories:** 8 defect types
  1. Corrosion
  2. Surface Scratch
  3. Crack
  4. Dent
  5. Porosity
  6. Contamination
  7. Misalignment
  8. Coating Defect

### Expanding the Dataset:

To add more training examples:

1. **Format:** Each line is a JSON object:
```json
{
  "instruction": "Analyze the following defect symptoms and identify the root cause.",
  "input": "Defect symptoms description...",
  "output": {
    "defect_type": "Type",
    "root_cause": "Cause...",
    "severity": "High/Medium/Low",
    "remediation": ["Step 1", "Step 2", ...],
    "safety_warnings": ["Warning 1", ...]
  }
}
```

2. **Add to file:** Append new examples to `sample_training_data.jsonl`

3. **Re-train:** Run `python scripts\finetune_llama.py` again

---

## 🎯 Expected Results

### Before Fine-Tuning (Base Llama 3.1):
- ❌ Generic responses
- ❌ May not follow structured format
- ❌ Limited semiconductor domain knowledge
- ❌ Inconsistent output quality

### After Fine-Tuning:
- ✅ Specialized defect diagnosis
- ✅ Consistent JSON output format
- ✅ Semiconductor-specific terminology
- ✅ Accurate root cause mapping
- ✅ Detailed remediation steps
- ✅ Appropriate safety warnings

---

## 🔍 Troubleshooting

### Issue: CUDA Out of Memory

**Solution:**
```python
# In finetune_llama.py, reduce:
BATCH_SIZE = 1
GRADIENT_ACCUMULATION_STEPS = 8
MAX_SEQ_LENGTH = 1024
```

### Issue: Model Download Fails

**Solution:**
```cmd
# Download manually from Hugging Face
# Set LOCAL_MODEL_PATH in finetune_llama.py
```

### Issue: Training is Slow

**Expected:** 30-60 minutes for 8 examples on RTX 4060
**If slower:** Check GPU utilization with `nvidia-smi`

### Issue: Ollama Import Fails

**Solution:**
```cmd
# Verify Ollama is running
ollama list

# Check GGUF file exists
dir data\models\*.gguf

# Manually create model
ollama create llama3.1-defect:8b -f data\models\Modelfile
```

---

## 📚 Additional Resources

### Documentation:
- **QLoRA Paper:** https://arxiv.org/abs/2305.14314
- **PEFT Library:** https://github.com/huggingface/peft
- **Llama 3.1:** https://ai.meta.com/blog/meta-llama-3-1/
- **Ollama:** https://ollama.ai/

### Tutorials:
- **Fine-Tuning with QLoRA:** https://huggingface.co/blog/4bit-transformers-bitsandbytes
- **LoRA Explained:** https://huggingface.co/docs/peft/conceptual_guides/lora

---

## ✅ Checklist

- [ ] Install fine-tuning dependencies
- [ ] Verify CUDA is working
- [ ] Run fine-tuning script
- [ ] Monitor training with TensorBoard
- [ ] Test fine-tuned model
- [ ] Convert to GGUF format
- [ ] Import to Ollama
- [ ] Update .env file
- [ ] Restart application
- [ ] Test in UI

---

## 🎉 Success!

Once complete, you'll have:
- ✅ Fine-tuned Llama 3.1 model for defect diagnosis
- ✅ Model running locally in Ollama
- ✅ Zero API costs
- ✅ Specialized semiconductor knowledge
- ✅ Production-ready diagnostic system

---

*Last Updated: May 31, 2026*
*Status: Ready for Fine-Tuning*
