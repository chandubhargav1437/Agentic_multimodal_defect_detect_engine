# ⚡ QUICK START GUIDE
## Get Running in 5 Minutes

---

## 🚀 FASTEST PATH TO DEMO

### **Step 1: Setup Environment** (2 minutes)

```bash
# Navigate to project
cd c:\D\MTECH_SEM2\applied_materials\defect_diagnostic_engine

# Create virtual environment
python -m venv venv

# Activate (Windows CMD)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### **Step 2: Configure API Key** (1 minute)

```bash
# Copy example
copy .env.example .env

# Edit .env (use notepad or any editor)
notepad .env
```

**Add your API key** (only ONE needed):
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-proj-YOUR-KEY-HERE
```

### **Step 3: Build Knowledge Base** (1 minute)

```bash
python scripts\ingest_docs.py
```

**Expected output**:
```
✅ FAISS index saved to data/faiss_index/ (47 vectors, dim=1024)
```

### **Step 4: Launch Application** (1 minute)

```bash
python frontend\app.py
```

**Open browser**: http://localhost:7860

---

## 🎯 FIRST TEST

1. **Upload any image** (even a photo from your phone)
2. **Enter query**: "What defect is this and how do I fix it?"
3. **Click**: 🚀 Analyze Defect
4. **Wait**: 10-15 seconds
5. **Review**:
   - Annotated image with bounding boxes
   - Defect label + confidence
   - Structured diagnostic report

---

## 🐛 TROUBLESHOOTING

### **Error: "FAISS index not found"**
```bash
python scripts\ingest_docs.py
```

### **Error: "API key not found"**
Check `.env` file has:
```env
OPENAI_API_KEY=sk-proj-...
```

### **Error: "Module not found"**
```bash
pip install -r requirements.txt
```

---

## 📚 NEXT STEPS

- Read: `COMPLETE_IMPLEMENTATION_GUIDE.md` for full details
- Read: `README.md` for architecture overview
- Run tests: `pytest tests/ -v`
- Try API: `uvicorn app.main:app --reload` (from backend/)

---

## 🎤 DEMO SCRIPT

**30-Second Pitch**:
> "We built an AI that sees defects like an engineer, searches for solutions like a librarian, and reasons like a senior consultant. Upload an image, get instant diagnosis with root cause, fix steps, and safety warnings - all in 10 seconds."

**Live Demo**:
1. Upload scratched metal image
2. Show bounding box detection
3. Show structured solution with 7 fields
4. Highlight: "This is RAG + Agents + Vision working together"

---

**You're ready to demo! 🚀**
