# 🧭 Quick Navigation Guide

## 📁 Where to Find What

### 🚀 I want to...

#### **Get Started**
- 📄 Read overview → `README.md`
- 📄 Quick start → `docs/guides/QUICK_START.md`
- 📄 Start here → `docs/guides/START_HERE.md`

#### **Install & Setup**
- 🔧 Quick install → `scripts/setup/QUICK_INSTALL.bat`
- 🔧 Manual install → `scripts/setup/MANUAL_INSTALL.bat`
- 📄 Setup steps → `docs/setup/SETUP_STEPS.md`
- 📄 Troubleshooting → `docs/setup/`

#### **Run the Application**
- 🚀 Launch app → `scripts/launch.bat`
- 🚀 Start backend → `scripts/START_BACKEND.bat`
- 🚀 Start frontend → `scripts/START_FRONTEND.bat`
- 🌐 Open frontend → http://127.0.0.1:7860

#### **Test the System**
- 🧪 Test detection → `scripts/testing/test_improved_detection.py`
- 🧪 Verify system → `scripts/testing/VERIFY_SYSTEM.bat`
- 🧪 Run all tests → `scripts/testing/run_tests.bat`
- 📄 Test guide → `docs/QUICK_TEST_GUIDE.txt`

#### **Understand the Architecture**
- 📄 System architecture → `docs/architecture/SYSTEM_ARCHITECTURE.md`
- 📄 System summary → `docs/architecture/COMPLETE_SYSTEM_SUMMARY.md`
- 📄 LangGraph flow → `docs/architecture/LANGGRAPH_FLOW_DIAGRAM.txt`
- 📄 Detection flow → `docs/architecture/DETECTION_FLOW.txt`

#### **Fine-tune the LLM**
- 📄 Fine-tuning guide → `docs/guides/FINETUNE_GUIDE.md`
- 📓 Mistral notebook → `notebooks/Finetune_Mistral_Colab.ipynb`
- 📄 Verification → `docs/verification/FINETUNED_LLM_VERIFICATION.md`
- 🔧 Start fine-tuning → `scripts/setup/FINETUNE_LLAMA.bat`

#### **Work with Multimodal Retrieval**
- 📄 Multimodal guide → `docs/guides/MULTIMODAL_QUICKSTART.md`
- 📄 Implementation → `docs/architecture/MULTIMODAL_IMPLEMENTATION_SUMMARY.md`
- 📄 Verification → `docs/verification/MULTIMODAL_NOW_ACTIVE.md`
- 🔧 Build index → `scripts/utilities/build_multimodal_index.py`

#### **Verify LangGraph Workflow**
- 📄 Workflow verification → `docs/verification/LANGGRAPH_AGENTIC_WORKFLOW_VERIFICATION.md`
- 📄 Retrieval verification → `docs/verification/LANGGRAPH_RETRIEVAL_VERIFICATION.md`
- 📄 Flow diagram → `docs/architecture/LANGGRAPH_FLOW_DIAGRAM.txt`

#### **Check Detection Improvements**
- 📄 Improvements complete → `docs/verification/DETECTION_IMPROVEMENTS_COMPLETE.md`
- 📄 Before/after comparison → `docs/verification/BEFORE_AFTER_COMPARISON.md`
- 📄 Improvements summary → `docs/architecture/IMPROVEMENTS_SUMMARY.md`

#### **Prepare for Demo/Interview**
- 📄 Demo guide → `docs/guides/DEMO_GUIDE.md`
- 📄 Interview guide → `docs/guides/INTERVIEW_GUIDE.md`
- 📄 Interview prep → `docs/guides/INTERVIEW_PREP_SUMMARY.md`
- 📄 Quick reference → `docs/guides/INTERVIEW_QUICK_REFERENCE.md`
- 📄 Presentation script → `docs/guides/PRESENTATION_SCRIPT.md`

#### **Check Project Status**
- 📄 Current status → `docs/status/CURRENT_STATUS_FINAL.md`
- 📄 Final status → `docs/status/FINAL_STATUS.md`
- 📄 Project status → `docs/status/PROJECT_STATUS_FINAL.md`

#### **View Test Images**
- 🖼️ Test outputs → `images/test_outputs/`
- 🖼️ Debug images → `images/debug/`

#### **Generate Test Data**
- 🔧 Generate wafer data → `scripts/setup/GENERATE_WAFER_DATA.bat`
- 🔧 Generate test image → `scripts/utilities/generate_test_image.py`
- 🔧 Generate new test → `scripts/utilities/generate_new_test_image.py`

#### **Rebuild Indexes**
- 🔧 Rebuild indexes → `scripts/utilities/rebuild_indexes.py`
- 🔧 Build multimodal → `scripts/utilities/build_multimodal_index.py`
- 🔧 Create minimal → `scripts/utilities/create_minimal_multimodal_index.py`

#### **Troubleshoot Issues**
- 📄 CUDA issues → `docs/setup/CUDA_ISSUE_SOLUTION.md`
- 📄 Network issues → `docs/setup/NETWORK_ISSUE_WORKAROUND.md`
- 📄 SSL fix → `docs/setup/SSL_FIX_APPLIED.md`
- 📄 YOLO download → `docs/setup/YOLO_DOWNLOAD_WORKAROUND.md`

---

## 📂 Folder Quick Reference

| Folder | Purpose | Key Files |
|--------|---------|-----------|
| `docs/guides/` | User guides & tutorials | QUICK_START.md, FINETUNE_GUIDE.md |
| `docs/status/` | Status reports | CURRENT_STATUS_FINAL.md |
| `docs/verification/` | Verification reports | LANGGRAPH_RETRIEVAL_VERIFICATION.md |
| `docs/setup/` | Setup & troubleshooting | SETUP_STEPS.md, CUDA_ISSUE_SOLUTION.md |
| `docs/architecture/` | Architecture docs | SYSTEM_ARCHITECTURE.md |
| `images/test_outputs/` | Test images | test_wafer_defect.jpg |
| `images/debug/` | Debug images | debug_frontend_annotated.jpg |
| `notebooks/` | Jupyter notebooks | Finetune_Mistral_Colab.ipynb |
| `scripts/setup/` | Setup scripts | QUICK_INSTALL.bat |
| `scripts/testing/` | Test scripts | test_improved_detection.py |
| `scripts/utilities/` | Utility scripts | rebuild_indexes.py |
| `backend/` | Backend code | app/main.py |
| `frontend/` | Frontend code | app.py |
| `data/` | Data files | knowledge_base/, faiss_index/ |

---

## 🎯 Common Tasks

### Task 1: First Time Setup
```
1. Read: README.md
2. Run: scripts/setup/QUICK_INSTALL.bat
3. Configure: .env
4. Start: scripts/launch.bat
5. Test: http://127.0.0.1:7860
```

### Task 2: Test Detection
```
1. Prepare image: images/test_outputs/test_wafer_defect.jpg
2. Run: python scripts/testing/test_improved_detection.py <image>
3. View results: Check console output and saved image
```

### Task 3: Fine-tune LLM
```
1. Read: docs/guides/FINETUNE_GUIDE.md
2. Open: notebooks/Finetune_Mistral_Colab.ipynb
3. Follow: Notebook instructions
4. Verify: docs/verification/FINETUNED_LLM_VERIFICATION.md
```

### Task 4: Rebuild Multimodal Index
```
1. Run: python scripts/utilities/rebuild_indexes.py
2. Verify: python scripts/testing/verify_multimodal.py
3. Check: docs/verification/MULTIMODAL_NOW_ACTIVE.md
```

### Task 5: Prepare for Demo
```
1. Read: docs/guides/DEMO_GUIDE.md
2. Review: docs/guides/PRESENTATION_SCRIPT.md
3. Practice: docs/guides/INTERVIEW_QUICK_REFERENCE.md
4. Test: scripts/testing/VERIFY_SYSTEM.bat
```

---

## 📱 Quick Commands

### Start Application
```bash
# Option 1: Use launcher
scripts\launch.bat

# Option 2: Start separately
scripts\START_BACKEND.bat
scripts\START_FRONTEND.bat
```

### Test Detection
```bash
# Test with specific image
python scripts\testing\test_improved_detection.py images\test_outputs\test_wafer_defect.jpg

# Verify green boxes
python scripts\testing\verify_green_pixels.py

# Test full pipeline
python scripts\testing\test_full_pipeline.py
```

### Rebuild Indexes
```bash
# Rebuild all indexes
python scripts\utilities\rebuild_indexes.py

# Build multimodal only
python scripts\utilities\build_multimodal_index.py

# Verify multimodal
python scripts\testing\verify_multimodal.py
```

### Check Status
```bash
# Check system status
python scripts\utilities\check_status.py

# Verify system
scripts\testing\VERIFY_SYSTEM.bat
```

---

## 🔍 Search Tips

### Find by Topic
- **LangGraph** → `docs/verification/LANGGRAPH_*.md`, `docs/architecture/LANGGRAPH_*.txt`
- **Multimodal** → `docs/guides/MULTIMODAL_*.md`, `docs/verification/MULTIMODAL_*.md`
- **Fine-tuning** → `docs/guides/FINETUNE_*.md`, `notebooks/Finetune_*.ipynb`
- **Detection** → `docs/verification/DETECTION_*.md`, `backend/app/vision/detector.py`
- **Setup** → `docs/setup/*.md`, `scripts/setup/*.bat`

### Find by File Type
- **Guides** → `docs/guides/*.md`
- **Status** → `docs/status/*.md`
- **Scripts** → `scripts/**/*.bat`, `scripts/**/*.py`
- **Images** → `images/**/*.jpg`
- **Notebooks** → `notebooks/*.ipynb`

---

## 📞 Help & Support

### Documentation Index
- 📄 Full structure → `FOLDER_STRUCTURE.md`
- 📄 This guide → `NAVIGATION_GUIDE.md`
- 📄 Quick reference → `docs/QUICK_REFERENCE_CARD.md`

### Key Documentation
- 📄 Main README → `README.md`
- 📄 Project docs → `PROJECT_DOCUMENTATION.md`
- 📄 System architecture → `docs/architecture/SYSTEM_ARCHITECTURE.md`

---

**Last Updated:** May 31, 2026
**Status:** ✅ Organized and Ready
