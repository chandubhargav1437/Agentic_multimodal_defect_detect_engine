# 🔬 Wafer Map Defect Training Data

## 📋 Overview

This guide explains how to generate realistic **wafer map defect patterns** for training your Llama model on semiconductor manufacturing defects.

---

## 🎯 Wafer Defect Patterns

The training data includes **8 common wafer map patterns** seen in semiconductor manufacturing:

### 1. **Center Defects** 🎯
- **Pattern:** Defects concentrated in wafer center
- **Causes:**
  - Chuck temperature non-uniformity
  - Center gas flow issues
  - Spin coating center bubble
  - Center contact damage

### 2. **Edge Defects** ⭕
- **Pattern:** Defects at wafer edge
- **Causes:**
  - Edge bead removal (EBR) issues
  - Edge handling damage
  - Edge exclusion zone contamination
  - Wafer edge chipping

### 3. **Scratch Pattern** ➖
- **Pattern:** Linear defects across wafer
- **Causes:**
  - Robotic arm contact
  - Particle on handling equipment
  - CMP pad defect
  - Wafer cassette damage

### 4. **Ring Pattern** 🔵
- **Pattern:** Circular ring of defects
- **Causes:**
  - Process chamber ring deposit
  - Temperature gradient ring
  - Gas flow ring pattern
  - Spin coating edge effect

### 5. **Random Defects** ⚫⚫⚫
- **Pattern:** Randomly distributed defects
- **Causes:**
  - Airborne particle contamination
  - Random process variation
  - Chemical contamination
  - Equipment particle generation

### 6. **Localized Cluster** 🔴
- **Pattern:** Defects clustered in specific region
- **Causes:**
  - Local contamination source
  - Localized process non-uniformity
  - Wafer handling damage
  - Local equipment malfunction

### 7. **Zone Defect** 🟦
- **Pattern:** Defects in specific quadrant
- **Causes:**
  - Multi-zone process imbalance
  - Gas distribution asymmetry
  - Temperature zone variation
  - Equipment zone malfunction

### 8. **Half Wafer Pattern** ◐
- **Pattern:** Defects on one half of wafer
- **Causes:**
  - Asymmetric gas flow
  - Wafer tilt during processing
  - Half-wafer contamination
  - Directional process issue

---

## 🚀 Quick Start

### Step 1: Generate Wafer Defect Data

```cmd
GENERATE_WAFER_DATA.bat
```

**Options:**
- Enter number of examples (default: 100)
- Script generates balanced dataset across all 8 patterns

### Step 2: Review Generated Data

```cmd
notepad data\training\wafer_defect_training_data.jsonl
```

### Step 3: Fine-Tune with Wafer Data

```cmd
FINETUNE_LLAMA.bat
```

The fine-tuning script automatically uses wafer defect data if available!

---

## 📊 Data Format

Each training example includes:

```json
{
  "instruction": "Analyze the following wafer map defect pattern and identify the root cause.",
  "input": "Wafer map shows center defect with 45 defects detected. Pattern: Defects concentrated in the center of the wafer. Defect type: particle. Wafer diameter: 300mm. Process step: Chemical Mechanical Planarization (CMP). Defects appear as particle on inspection.",
  "output": {
    "defect_type": "Center Defect - Particle",
    "pattern": "center",
    "root_cause": "Chuck temperature non-uniformity",
    "severity": "High",
    "defect_count": 45,
    "process_step": "Chemical Mechanical Planarization (CMP)",
    "remediation": [
      "Immediately quarantine affected wafer lot",
      "Review Chemical Mechanical Planarization (CMP) process parameters for deviations",
      "Inspect equipment for signs of malfunction or contamination",
      "Check chuck temperature uniformity and calibration",
      "Verify center gas flow rates and distribution",
      "Inspect wafer center contact points for damage",
      "Recalibrate center alignment system",
      "Implement 100% inspection for next 3 lots",
      "Document findings and update process control plan"
    ],
    "safety_warnings": [
      "High severity particle defects can cause device failure",
      "Do not proceed to next process step without engineering approval",
      "Particulate defects can cause yield loss in multiple layers",
      "Pattern indicates systematic issue requiring immediate investigation"
    ],
    "when_to_escalate": "Systematic pattern indicates equipment or process issue | Escalate if defect count exceeds control limits | Escalate if pattern repeats in subsequent lots | Escalate if root cause cannot be identified within 4 hours"
  }
}
```

---

## 🎲 Data Generation Details

### Defect Types Included:
- Particle
- Scratch
- Residue
- Stain
- Pit
- Bump
- Crack
- Chipping
- Delamination
- Void
- Discoloration
- Contamination

### Process Steps Covered:
- Photolithography
- Etching
- Deposition (CVD/PVD)
- Chemical Mechanical Planarization (CMP)
- Ion Implantation
- Diffusion
- Cleaning
- Inspection
- Wafer Handling
- Packaging

### Severity Levels:
- Critical
- High
- Medium
- Low

---

## 📈 Recommended Dataset Sizes

| Use Case | Examples | Training Time (RTX 4060) |
|----------|----------|--------------------------|
| Quick Test | 50 | 20-30 min |
| Development | 100 | 30-60 min |
| Production | 500 | 2-3 hours |
| High Quality | 1000+ | 4-6 hours |

---

## 🔧 Customization

### Generate Specific Number of Examples:

```cmd
python scripts\generate_wafer_defect_data.py --count 500
```

### Append to Existing Data:

```cmd
python scripts\generate_wafer_defect_data.py --count 100 --append
```

### Custom Output Path:

```cmd
python scripts\generate_wafer_defect_data.py --count 200 --output data\training\custom_data.jsonl
```

---

## 🔄 Combining Datasets

### Combine with Original Sample Data:

```cmd
copy data\training\sample_training_data.jsonl + data\training\wafer_defect_training_data.jsonl data\training\combined_training_data.jsonl
```

Then update `finetune_llama.py`:
```python
TRAINING_DATA_PATH = ROOT / "data" / "training" / "combined_training_data.jsonl"
```

---

## 📊 Dataset Statistics

After generation, you'll see:

```
Dataset Statistics:
  Total examples: 100

  Examples per pattern:
    center: 13
    cluster: 12
    edge: 13
    half_wafer: 12
    random: 13
    ring: 12
    scratch: 13
    zone: 12
```

Balanced distribution ensures the model learns all patterns equally!

---

## 🎯 Why Wafer-Specific Data?

### Generic Defect Data:
```
"Defect shows brown discoloration..."
```
❌ Not specific to semiconductor manufacturing
❌ Doesn't include wafer map patterns
❌ Missing process-specific context

### Wafer Defect Data:
```
"Wafer map shows center defect with 45 defects detected. 
Pattern: Defects concentrated in the center of the wafer. 
Process step: Chemical Mechanical Planarization (CMP)..."
```
✅ Semiconductor-specific terminology
✅ Includes wafer map pattern information
✅ Process step context
✅ Realistic defect counts and distributions

---

## 🧪 Testing the Model

After fine-tuning with wafer data, test with:

```python
# Test input
"Wafer map shows ring pattern with 80 defects. 
Defects form circular ring at 120mm radius. 
Process: CVD deposition. 
Defect type: residue."

# Expected output
{
  "defect_type": "Ring Pattern - Residue",
  "pattern": "ring",
  "root_cause": "Process chamber ring deposit",
  "remediation": [
    "Clean process chamber and remove ring deposits",
    "Verify temperature uniformity across wafer",
    ...
  ]
}
```

---

## 📚 Real-World Wafer Map Patterns

The generated data is based on actual wafer map defect patterns seen in:

1. **Fab Operations**
   - Equipment malfunction patterns
   - Process variation signatures
   - Contamination events

2. **Yield Analysis**
   - Systematic vs random defects
   - Pattern recognition for root cause
   - Defect density analysis

3. **Process Control**
   - SPC (Statistical Process Control) violations
   - Excursion detection
   - Trend analysis

---

## 🔍 Data Quality

Each generated example includes:

✅ **Realistic defect counts** (5-200 based on pattern)
✅ **Appropriate severity levels** (Critical/High/Medium/Low)
✅ **Process-specific root causes**
✅ **Detailed remediation steps** (8-10 steps)
✅ **Safety warnings** (3-5 warnings)
✅ **Escalation criteria**
✅ **Pattern-specific characteristics**

---

## 🎓 For Your Demo/Interview

You can say:

> "We generated 100+ synthetic wafer map defect examples covering 8 common patterns: center, edge, scratch, ring, random, cluster, zone, and half-wafer defects. Each example includes the defect pattern, root cause, process step, and detailed remediation steps. This trains the model to recognize wafer map patterns and provide semiconductor-specific diagnostics."

---

## ✅ Checklist

- [ ] Run `GENERATE_WAFER_DATA.bat`
- [ ] Generate 100+ examples
- [ ] Review generated data
- [ ] Run `FINETUNE_LLAMA.bat`
- [ ] Test with wafer map scenarios
- [ ] Verify pattern recognition
- [ ] Deploy to production

---

## 🚀 Next Steps

1. **Generate Data:**
   ```cmd
   GENERATE_WAFER_DATA.bat
   ```

2. **Fine-Tune Model:**
   ```cmd
   FINETUNE_LLAMA.bat
   ```

3. **Test Model:**
   ```cmd
   python scripts\test_finetuned_model.py
   ```

4. **Deploy:**
   ```cmd
   python scripts\export_to_ollama.py
   ```

---

*Last Updated: May 31, 2026*
*Status: Ready to Generate Wafer Defect Data*
