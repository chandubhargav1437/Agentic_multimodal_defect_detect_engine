# ✅ Files Uploaded to Google Drive - Next Steps

## 🎯 What to Do Now

You've uploaded the files to Google Drive. Here's exactly what to do next:

---

## 📋 Step-by-Step Instructions

### Step 1: Open Google Colab

1. Go to: **https://colab.research.google.com**
2. Sign in with your Google account (same one with the files)

---

### Step 2: Open the Notebook from Drive

1. In Colab, click **File** → **Open notebook**
2. Click the **Google Drive** tab
3. Navigate to where you uploaded `Finetune_Llama_Colab.ipynb`
4. Click on the notebook to open it

**OR**

1. Go to your Google Drive
2. Find `Finetune_Llama_Colab.ipynb`
3. Right-click → **Open with** → **Google Colaboratory**

---

### Step 3: Enable GPU (CRITICAL!)

⚠️ **This is the most important step!**

1. Click **Runtime** (in the top menu)
2. Click **Change runtime type**
3. Under **Hardware accelerator**, select: **T4 GPU**
4. Click **Save**

You should see "Connected" with a green checkmark at the top right.

---

### Step 4: Mount Google Drive

Add this cell at the beginning (or it might already be there):

```python
from google.colab import drive
drive.mount('/content/drive')
```

Run this cell (click the Play button ▶️)

You'll be asked to:
1. Click the link
2. Choose your Google account
3. Click "Allow"
4. Copy the authorization code
5. Paste it back in Colab

---

### Step 5: Update File Paths

Since your files are in Google Drive, update the file path in Cell 3:

**Original:**
```python
with open('wafer_defect_training_data.jsonl', 'r') as f:
```

**Change to:**
```python
# Update this path to where you saved the file in Drive
with open('/content/drive/MyDrive/wafer_defect_training_data.jsonl', 'r') as f:
```

**Note:** Adjust the path based on where you saved the file in your Drive.

---

### Step 6: Run All Cells

Now you can run the notebook:

**Option A: Run All at Once**
1. Click **Runtime** → **Run all**
2. Wait for completion (~45-60 minutes)

**Option B: Run Cell by Cell**
1. Click the Play button (▶️) on each cell
2. Wait for each cell to complete before moving to the next
3. Watch the progress

---

### Step 7: Monitor Progress

You'll see output like:

```
Cell 1: Installing dependencies... ✓
Cell 2: (Skipped - using Drive instead)
Cell 3: Loading data... 
        Loaded 100 training examples ✓
Cell 4: Loading model... (5-10 minutes)
        Model loaded successfully! ✓
Cell 5: Applying LoRA...
        Trainable parameters: 67,108,864 (0.84%) ✓
Cell 6: Training... (30-60 minutes) ☕
        [5/375] loss: 2.345
        [10/375] loss: 2.123
        ...
        Training complete! ✓
Cell 7: Testing model... ✓
Cell 8: Downloading model... ✓
```

---

### Step 8: Download the Fine-Tuned Model

After training completes, Cell 8 will:
1. Zip the model
2. Automatically download `llama-3.1-8b-defect-lora.zip` to your computer

**Save it to:**
```
c:\D\MTECH_SEM2\applied_materials\defect_diagnostic_engine\data\models\
```

---

## 🔧 Alternative: Save to Drive Instead of Download

If you prefer to save the model to Google Drive instead of downloading:

**Replace Cell 8 with:**

```python
# Copy model to Google Drive
import shutil
shutil.copytree(
    'llama-3.1-8b-defect-lora',
    '/content/drive/MyDrive/llama-3.1-8b-defect-lora'
)
print("Model saved to Google Drive!")
```

Then you can download it later from Drive at your convenience.

---

## ⏱️ Timeline

```
┌─────────────────────────────────────────────────────────────┐
│ Mount Drive                                       1 minute  │
├─────────────────────────────────────────────────────────────┤
│ Install Dependencies                            2-3 minutes │
├─────────────────────────────────────────────────────────────┤
│ Load Data                                        10 seconds │
├─────────────────────────────────────────────────────────────┤
│ Load Model (first time)                        5-10 minutes │
├─────────────────────────────────────────────────────────────┤
│ Apply LoRA                                       30 seconds │
├─────────────────────────────────────────────────────────────┤
│ Training (100 examples)                       30-60 minutes │ ☕
├─────────────────────────────────────────────────────────────┤
│ Test Model                                       30 seconds │
├─────────────────────────────────────────────────────────────┤
│ Download/Save                                   2-3 minutes │
└─────────────────────────────────────────────────────────────┘
TOTAL: ~40-80 minutes
```

---

## 📝 Updated Cell 3 (Load Data from Drive)

Replace Cell 3 with this:

```python
import json
from datasets import Dataset

# Mount Google Drive (if not already mounted)
from google.colab import drive
drive.mount('/content/drive')

# Load training data from Google Drive
# UPDATE THIS PATH to match where you saved the file
data_path = '/content/drive/MyDrive/wafer_defect_training_data.jsonl'

data = []
with open(data_path, 'r') as f:
    for line in f:
        data.append(json.loads(line))

print(f"Loaded {len(data)} training examples")

# Format for instruction tuning
formatted_data = []
for item in data:
    output_json = json.dumps(item['output'], indent=2)
    text = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are an expert defect diagnostic engineer specializing in semiconductor manufacturing. Analyze defect symptoms and provide detailed root cause analysis with remediation steps.<|eot_id|><|start_header_id|>user<|end_header_id|>

{item['instruction']}

Defect Symptoms: {item['input']}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

{output_json}<|eot_id|>"""
    formatted_data.append({'text': text})

dataset = Dataset.from_list(formatted_data)
print(f"Formatted {len(dataset)} examples")
```

---

## ⚠️ Important Tips

### 1. Keep the Tab Open
- Colab disconnects after 90 minutes of inactivity
- Keep the browser tab open
- Check occasionally during training

### 2. GPU is Essential
- Make sure you selected **T4 GPU**
- Check: Runtime → Change runtime type
- You should see "GPU" in the top right

### 3. Free Tier Limits
- Google Colab free tier: ~12 hours GPU per day
- Your training: ~1 hour
- Plenty of time! ✅

### 4. If Disconnected
- Colab saves checkpoints every 50 steps
- You can resume from the last checkpoint
- Or just restart (it's only ~1 hour)

---

## 🐛 Troubleshooting

### "No GPU available"
**Solution:** 
- Runtime → Change runtime type
- Select T4 GPU
- Save

### "File not found"
**Solution:**
- Check the file path in Cell 3
- Make sure Drive is mounted
- Verify file name is correct

### "Out of memory"
**Solution:**
- Already optimized for 8GB
- Should work fine with T4 GPU
- If issues, reduce batch size (already at minimum)

### "Training is slow"
**Solution:**
- Make sure GPU is enabled (check top right)
- 30-60 minutes is normal for 100 examples
- Be patient! ☕

---

## ✅ Checklist

- [x] Files uploaded to Google Drive
- [ ] Open Google Colab
- [ ] Open notebook from Drive
- [ ] Enable T4 GPU
- [ ] Mount Google Drive
- [ ] Update file path in Cell 3
- [ ] Run all cells
- [ ] Wait for training (~45 min)
- [ ] Download fine-tuned model
- [ ] Extract and use locally

---

## 🎉 You're Almost There!

Just a few more steps and your model will be training!

**Next:** Open Colab and follow the steps above.

---

*Created: May 31, 2026*
*Status: Files in Drive - Ready to Run*
*Platform: Google Colab (Free T4 GPU)*
