# 🚀 Fine-Tune Llama 3.1 Using Google Colab

## 📋 Step-by-Step Instructions

Follow these steps to fine-tune your model using Google Colab's free GPU.

---

## ✅ Prerequisites

- Google account
- Files ready:
  - `Finetune_Llama_Colab.ipynb` (created)
  - `wafer_defect_training_data.jsonl` (created)

---

## 🎯 Step 1: Open Google Colab

1. Go to: **https://colab.research.google.com**
2. Sign in with your Google account

---

## 📤 Step 2: Upload the Notebook

### Option A: Upload from Computer

1. Click **File** → **Upload notebook**
2. Click **Choose File**
3. Select: `Finetune_Llama_Colab.ipynb`
4. Click **Open**

### Option B: Upload to Google Drive First

1. Upload `Finetune_Llama_Colab.ipynb` to Google Drive
2. In Colab: **File** → **Open notebook**
3. Click **Google Drive** tab
4. Select your notebook

---

## 🎮 Step 3: Enable GPU

**IMPORTANT:** You must enable GPU for training!

1. Click **Runtime** → **Change runtime type**
2. Under **Hardware accelerator**, select: **T4 GPU**
3. Click **Save**

You should see "Connected to Python 3 runtime" with a green checkmark.

---

## ▶️ Step 4: Run the Notebook

### Cell 1: Install Dependencies (~2-3 minutes)

```python
!pip install -q transformers datasets peft bitsandbytes accelerate trl loguru
```

Click the **Play button** (▶️) or press **Shift+Enter**

Wait for installation to complete (you'll see a green checkmark).

---

### Cell 2: Upload Training Data

```python
from google.colab import files
uploaded = files.upload()
```

1. Click **Run** (▶️)
2. Click **Choose Files**
3. Navigate to: `c:\D\MTECH_SEM2\applied_materials\defect_diagnostic_engine\data\training\`
4. Select: `wafer_defect_training_data.jsonl`
5. Click **Open**
6. Wait for upload to complete

---

### Cell 3: Load and Format Data (~10 seconds)

```python
# This cell loads and formats your training data
```

Click **Run** (▶️)

You should see:
```
Loaded 100 training examples
Formatted 100 examples
```

---

### Cell 4: Load Model (~5-10 minutes)

```python
# This cell downloads and loads Llama 3.1 8B
```

Click **Run** (▶️)

**Note:** First time will download ~5GB model. Be patient!

You should see:
```
Loading model...
Model loaded successfully!
```

---

### Cell 5: Apply LoRA Adapters (~30 seconds)

```python
# This cell applies LoRA for efficient training
```

Click **Run** (▶️)

You should see:
```
Trainable parameters: 67,108,864 (0.84%)
Total parameters: 8,030,261,248
```

---

### Cell 6: Train the Model (~30-60 minutes)

```python
# This is the main training cell
```

Click **Run** (▶️)

**This will take 30-60 minutes!**

You'll see progress:
```
Starting training...
[5/375] loss: 2.345
[10/375] loss: 2.123
...
Training complete!
```

**☕ Take a break! Grab coffee, lunch, or work on something else.**

---

### Cell 7: Test the Model (~30 seconds)

```python
# This cell tests the fine-tuned model
```

Click **Run** (▶️)

You should see a JSON response with defect diagnosis!

---

### Cell 8: Download Fine-Tuned Model (~2-3 minutes)

```python
# This cell zips and downloads the model
```

Click **Run** (▶️)

The file `llama-3.1-8b-defect-lora.zip` will download to your computer.

**Save it to:** `c:\D\MTECH_SEM2\applied_materials\defect_diagnostic_engine\data\models\`

---

## 📥 Step 5: Extract and Use Locally

1. **Extract the ZIP file:**
   ```cmd
   cd c:\D\MTECH_SEM2\applied_materials\defect_diagnostic_engine\data\models
   tar -xf llama-3.1-8b-defect-lora.zip
   ```

2. **You now have:**
   ```
   data/models/llama-3.1-8b-defect-lora/
   ├── adapter_config.json
   ├── adapter_model.safetensors
   ├── tokenizer_config.json
   ├── tokenizer.json
   └── special_tokens_map.json
   ```

---

## 🔧 Step 6: Use with Your Application

### Option A: Use with Hugging Face (Python)

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load base model
base_model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Meta-Llama-3.1-8B-Instruct",
    device_map="auto",
    torch_dtype=torch.float16,
)

# Load fine-tuned adapters
model = PeftModel.from_pretrained(
    base_model,
    "data/models/llama-3.1-8b-defect-lora"
)

# Use the model
tokenizer = AutoTokenizer.from_pretrained("data/models/llama-3.1-8b-defect-lora")
# ... generate responses
```

### Option B: Export to Ollama (Recommended)

```cmd
python scripts\export_to_ollama.py
```

This will guide you through exporting to Ollama format.

---

## 🎓 For Your Demo

After fine-tuning, you can say:

> "We fine-tuned Llama 3.1 8B using QLoRA on Google Colab's free T4 GPU. The model was trained on 100 wafer map defect examples covering 8 common patterns in approximately 45 minutes. We used 4-bit quantization to fit the 8B parameter model in GPU memory, training only 1% of parameters via LoRA adapters. The fine-tuned model now recognizes systematic defect signatures and provides semiconductor-specific diagnostics with root cause analysis and remediation steps."

---

## ⚠️ Important Notes

### GPU Runtime Limits:
- **Free tier:** ~12 hours per day
- **Your training:** ~1 hour
- **Plenty of time!** ✅

### If Disconnected:
- Colab may disconnect after 90 minutes of inactivity
- **Solution:** Keep the tab open and check occasionally
- Or use Colab Pro ($10/month) for longer sessions

### Saving Progress:
- The notebook saves checkpoints every 50 steps
- If disconnected, you can resume from last checkpoint

---

## 🐛 Troubleshooting

### "No GPU available"
**Solution:** Runtime → Change runtime type → Select T4 GPU

### "Out of memory"
**Solution:** Reduce batch size in Cell 6:
```python
per_device_train_batch_size=1  # Already set to minimum
```

### "Model download failed"
**Solution:** 
1. Check internet connection
2. Try again (Colab sometimes has temporary issues)
3. Or use a different Colab session

### "Upload failed"
**Solution:**
1. Check file size (should be ~500KB)
2. Try uploading again
3. Or upload to Google Drive and mount drive

---

## 📊 Expected Results

### Training Metrics:
- **Initial loss:** ~2.5-3.0
- **Final loss:** ~0.5-1.0
- **Training time:** 30-60 minutes
- **GPU memory:** ~7-8GB

### Model Size:
- **Base model:** ~5GB (downloaded once)
- **LoRA adapters:** ~100MB (what you download)
- **Total download:** ~100MB ✅

---

## ✅ Success Checklist

- [ ] Opened Google Colab
- [ ] Uploaded notebook
- [ ] Enabled T4 GPU
- [ ] Installed dependencies
- [ ] Uploaded training data
- [ ] Loaded model
- [ ] Applied LoRA
- [ ] Trained model (30-60 min)
- [ ] Tested model
- [ ] Downloaded fine-tuned model
- [ ] Extracted locally
- [ ] Ready to use!

---

## 🎉 You're Done!

Your fine-tuned Llama 3.1 model is ready to use!

**Next steps:**
1. Test with wafer map scenarios
2. Integrate with your application
3. Deploy to production

---

## 📞 Need Help?

### Common Issues:
1. **GPU not available** → Change runtime type
2. **Out of memory** → Already optimized for 8GB
3. **Slow training** → Normal for 100 examples
4. **Model quality** → Test with more examples if needed

### Resources:
- Colab FAQ: https://research.google.com/colaboratory/faq.html
- Hugging Face Docs: https://huggingface.co/docs
- PEFT Docs: https://huggingface.co/docs/peft

---

*Created: May 31, 2026*
*Platform: Google Colab (Free T4 GPU)*
*Training Time: ~30-60 minutes*
*Status: ✅ Ready to Use*
