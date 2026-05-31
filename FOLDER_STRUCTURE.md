# 📁 Project Folder Structure

## Overview
This document describes the organized folder structure of the Defect Diagnostic Engine project.

---

## 📂 Root Directory

```
defect_diagnostic_engine/
├── 📄 README.md                    # Main project documentation
├── 📄 PROJECT_DOCUMENTATION.md     # Comprehensive project documentation
├── 📄 .env                         # Environment configuration
├── 📄 .env.example                 # Example environment configuration
├── 📄 requirements.txt             # Python dependencies
├── 📄 requirements_finetuning.txt  # Fine-tuning specific dependencies
│
├── 📁 backend/                     # FastAPI backend application
├── 📁 frontend/                    # Gradio frontend application
├── 📁 data/                        # Data files (models, knowledge base, FAISS index)
├── 📁 docs/                        # 📚 All documentation (organized)
├── 📁 images/                      # 🖼️ Test images and debug outputs
├── 📁 notebooks/                   # 📓 Jupyter notebooks for fine-tuning
├── 📁 scripts/                     # 🔧 Utility and setup scripts
├── 📁 tests/                       # Unit and integration tests
└── 📁 venv/                        # Python virtual environment
```

---

## 📚 Documentation Structure (`docs/`)

### 📁 docs/guides/
**User guides, tutorials, and how-to documents**

- `COLAB_INSTRUCTIONS.md` - Google Colab setup instructions
- `COLAB_NEXT_STEPS.md` - Next steps after Colab setup
- `COLAB_QUICK_START.txt` - Quick start for Colab
- `COMPLETE_IMPLEMENTATION_GUIDE.md` - Complete implementation guide
- `DEMO_GUIDE.md` - Demo presentation guide
- `DEFECT_IMAGE_GUIDE.md` - Guide for defect image preparation
- `FINETUNE_GUIDE.md` - LLM fine-tuning guide
- `INSTALL_IN_BACKGROUND.md` - Background installation guide
- `INTERVIEW_GUIDE.md` - Interview preparation guide
- `INTERVIEW_PREP_SUMMARY.md` - Interview prep summary
- `INTERVIEW_QUICK_REFERENCE.md` - Quick interview reference
- `MISTRAL_QUICK_START.txt` - Mistral model quick start
- `MULTIMODAL_QUICKSTART.md` - Multimodal retrieval quick start
- `OLLAMA_SETUP_GUIDE.md` - Ollama local LLM setup
- `PRESENTATION_SCRIPT.md` - Presentation script
- `QUICK_START_COLAB.txt` - Colab quick start
- `QUICK_START.md` - General quick start guide
- `RESUME_DEFENSE_GUIDE.md` - Resume defense guide
- `START_FINETUNING.txt` - Fine-tuning start guide
- `START_HERE.md` - Project start guide
- `WAFER_DEFECT_DATA_GUIDE.md` - Wafer defect data guide
- `WHICH_NOTEBOOK_TO_USE.txt` - Notebook selection guide

### 📁 docs/status/
**Project status reports and progress tracking**

- `ALL_ISSUES_FIXED.txt` - All issues fixed status
- `APP_READY.txt` - Application ready status
- `APP_RUNNING_STATUS.md` - Application running status
- `APPLICATION_RUNNING.txt` - Application running confirmation
- `CURRENT_STATUS_COMPLETE.md` - Current complete status
- `CURRENT_STATUS_FINAL.md` - Final current status
- `DATA_GENERATED_SUCCESS.md` - Data generation success
- `DEMO_READY.md` - Demo ready status
- `DETECTOR_FIXED.txt` - Detector fixed status
- `FINAL_STATUS_FINETUNING.md` - Fine-tuning final status
- `FINAL_STATUS_SUMMARY.md` - Final status summary
- `FINAL_STATUS.md` - Final status report
- `FINAL_WORKING_STATUS.txt` - Final working status
- `FINETUNED_MODEL_READY.txt` - Fine-tuned model ready
- `FINETUNING_READY.md` - Fine-tuning ready status
- `FIXED_AND_READY.txt` - Fixed and ready status
- `MULTIMODAL_STATUS.md` - Multimodal retrieval status
- `PROJECT_STATUS_FINAL.md` - Project final status
- `READY_TO_FINETUNE.md` - Ready to fine-tune status
- `TEST_IMAGES_READY.txt` - Test images ready
- `YOLO_STATUS.md` - YOLO detection status

### 📁 docs/verification/
**Verification reports and implementation confirmations**

- `ANNOTATED_IMAGE_FIXED.md` - Annotated image fix verification
- `ARCHITECTURE_MATCH.md` - Architecture match verification
- `AUTHORIZATION_ISSUE_SOLVED.md` - Authorization fix verification
- `BEFORE_AFTER_COMPARISON.md` - Before/after detection comparison
- `DETECTION_IMPROVEMENTS_COMPLETE.md` - Detection improvements complete
- `DETECTION_IMPROVEMENTS.md` - Detection improvements details
- `FINETUNED_LLM_VERIFICATION.md` - Fine-tuned LLM verification
- `KNOWLEDGE_BASE_UPDATED.md` - Knowledge base update verification
- `LANGGRAPH_AGENTIC_WORKFLOW_VERIFICATION.md` - LangGraph workflow verification
- `LANGGRAPH_RETRIEVAL_VERIFICATION.md` - LangGraph retrieval verification
- `MULTIMODAL_NOW_ACTIVE.md` - Multimodal retrieval active verification
- `RESUME_VERIFICATION_CHECKLIST.md` - Resume verification checklist
- `RESUME_VERIFICATION_COMPLETE.md` - Resume verification complete
- `YOLOV8_WORKING.md` - YOLOv8 working verification

### 📁 docs/setup/
**Setup instructions, troubleshooting, and workarounds**

- `CUDA_ISSUE_SOLUTION.md` - CUDA issue solutions
- `DO_THIS_NOW.md` - Immediate setup actions
- `NETWORK_ISSUE_WORKAROUND.md` - Network issue workarounds
- `SETUP_NOW.md` - Setup instructions
- `SETUP_STEPS.md` - Detailed setup steps
- `SSL_FIX_APPLIED.md` - SSL fix documentation
- `START_COLAB_FINETUNING.md` - Colab fine-tuning start
- `ULTRA_CONSERVATIVE_FIX.md` - Conservative fix approach
- `USE_MISTRAL_INSTEAD.md` - Mistral model usage
- `YOLO_DOWNLOAD_WORKAROUND.md` - YOLO download workaround

### 📁 docs/architecture/
**System architecture, design documents, and technical summaries**

- `COMPLETE_PROJECT_SUMMARY.md` - Complete project summary
- `COMPLETE_SYSTEM_SUMMARY.md` - Complete system summary
- `DEFECT_DETECTION_ENHANCED.md` - Enhanced detection architecture
- `DETECTION_FLOW.txt` - Detection flow diagram
- `DOCUMENTATION_INDEX.md` - Documentation index
- `FINAL_SUMMARY.md` - Final project summary
- `FIX_SUMMARY.md` - Fix summary
- `GPT4_VISION_MODE.md` - GPT-4 Vision mode architecture
- `IMPROVEMENTS_SUMMARY.md` - Improvements summary
- `INTEGRATE_FINETUNED_MODEL.md` - Fine-tuned model integration
- `LANGGRAPH_FLOW_DIAGRAM.txt` - LangGraph flow diagram
- `LLM_FINE_TUNING_IMPLEMENTED.md` - LLM fine-tuning implementation
- `MULTIMODAL_IMPLEMENTATION_SUMMARY.md` - Multimodal implementation
- `MULTIMODAL_RETRIEVAL.md` - Multimodal retrieval architecture
- `OLLAMA_IMPLEMENTATION_SUMMARY.md` - Ollama implementation
- `PROGRESS_TRACKER.md` - Progress tracking
- `PROJECT_CONTEXT.md` - Project context
- `PROJECT_TIMELINE.md` - Project timeline
- `REQUIREMENTS_COMPARISON.md` - Requirements comparison
- `SYSTEM_ARCHITECTURE.md` - System architecture
- `SYSTEM_SUMMARY.md` - System summary
- `WHATS_NEW_V2.md` - Version 2 changes
- `YOLO_FIRST_MODE.md` - YOLO-first mode architecture

### 📁 docs/ (root level)
**Quick reference and fix documentation**

- `FINAL_FIXES.md` - Final fixes documentation
- `FINAL_FIX_COMPLETE.txt` - Final fix complete
- `FINAL_FIX_GREEN_BOXES.txt` - Green boxes fix
- `FIXED_GREEN_BOXES.txt` - Fixed green boxes
- `GREEN_BBOX_UPDATE.md` - Green bounding box update
- `GREEN_BOXES_FIXED.txt` - Green boxes fixed
- `GREEN_BOXES_SOLUTION.md` - Green boxes solution
- `QUICK_REFERENCE_CARD.md` - Quick reference card
- `QUICK_REFERENCE.txt` - Quick reference
- `QUICK_TEST_GUIDE.txt` - Quick test guide
- `README_FINAL.md` - Final README
- `README_FIXES.md` - README fixes
- `README_GREEN_BOXES.txt` - Green boxes README
- `README_MULTIMODAL.md` - Multimodal README
- `RUN_THIS_FIRST.txt` - Run this first
- `START_HERE.txt` - Start here
- `START_NOW.txt` - Start now
- `SUMMARY.txt` - Project summary
- `WHITE_TEXT_UPDATE.md` - White text update

---

## 🖼️ Images Structure (`images/`)

### 📁 images/test_outputs/
**Test output images with detection results**

- `test_output_with_green_boxes.jpg` - Test output with green boxes
- `test_pipeline_output_with_boxes.jpg` - Pipeline output with boxes
- `test_simple_green_boxes.jpg` - Simple green boxes test
- `test_wafer_defect.jpg` - Test wafer defect image
- `test_wafer_new.jpg` - New test wafer image

### 📁 images/debug/
**Debug output images**

- `debug_frontend_annotated.jpg` - Frontend debug annotated image
- `test_detector_debug_output.jpg` - Detector debug output

---

## 📓 Notebooks Structure (`notebooks/`)

**Jupyter notebooks for LLM fine-tuning**

- `Finetune_Llama_Colab_WithToken.ipynb` - Llama fine-tuning with token
- `Finetune_Llama_Colab.ipynb` - Llama fine-tuning
- `Finetune_Mistral_Colab.ipynb` - Mistral fine-tuning (USED)

---

## 🔧 Scripts Structure (`scripts/`)

### 📁 scripts/setup/
**Setup and installation scripts**

- `FINETUNE_LLAMA.bat` - Fine-tune Llama script
- `GENERATE_WAFER_DATA.bat` - Generate wafer data
- `INSTALL_PYTORCH_CUDA.bat` - Install PyTorch with CUDA
- `install_remaining.bat` - Install remaining dependencies
- `MANUAL_INSTALL.bat` - Manual installation
- `QUICK_INSTALL.bat` - Quick installation
- `SETUP_OLLAMA.bat` - Setup Ollama
- `setup.bat` - Main setup script

### 📁 scripts/testing/
**Testing and verification scripts**

- `run_tests.bat` - Run all tests
- `SHOW_RESULTS.bat` - Show test results
- `START_AND_TEST.bat` - Start and test
- `TEST_GREEN_BOXES.txt` - Green boxes test
- `test_cv_heuristics.py` - Test CV heuristics
- `test_detection.py` - Test detection
- `test_detector_debug.py` - Debug detector test
- `test_full_pipeline.py` - Test full pipeline
- `test_improved_detection.py` - Test improved detection
- `test_multimodal_active.py` - Test multimodal active
- `test_multimodal_retrieval.py` - Test multimodal retrieval
- `test_simple_boxes.py` - Test simple boxes
- `test_yolo.py` - Test YOLO
- `verify_green_pixels.py` - Verify green pixels
- `verify_multimodal.py` - Verify multimodal
- `VERIFY_GREEN_BOXES.bat` - Verify green boxes
- `VERIFY_SYSTEM.bat` - Verify system

### 📁 scripts/utilities/
**Utility scripts for data processing and indexing**

- `build_multimodal_index.py` - Build multimodal FAISS index
- `check_status.py` - Check system status
- `create_minimal_multimodal_index.py` - Create minimal multimodal index
- `generate_new_test_image.py` - Generate new test image
- `generate_test_image.py` - Generate test image
- `rebuild_indexes.py` - Rebuild FAISS indexes

### 📁 scripts/ (root level)
**Launcher scripts**

- `launch.bat` - Main launcher
- `RUN_APP_PORT_7861.bat` - Run app on port 7861
- `START_APP_NOW.bat` - Start app now
- `START_BACKEND.bat` - Start backend
- `START_FRONTEND.bat` - Start frontend

---

## 🗂️ Data Structure (`data/`)

```
data/
├── 📁 .embed_cache/              # Embedding cache
├── 📁 faiss_index/               # FAISS vector indexes
│   ├── multimodal/               # Multimodal index (896-dim)
│   └── text_only/                # Text-only index (384-dim)
├── 📁 knowledge_base/            # Knowledge base JSON files
│   └── defect_knowledge.json    # Semiconductor wafer defect knowledge
├── 📁 models/                    # Model weights
│   ├── yolov8n.pt               # YOLOv8 nano model
│   └── mistral-7b-defect-lora/  # Fine-tuned Mistral 7B (QLoRA)
└── 📁 training/                  # Training data
    └── wafer_defect_training_data.jsonl  # Fine-tuning dataset
```

---

## 🔙 Backend Structure (`backend/`)

```
backend/
├── 📁 app/
│   ├── 📁 agents/                # LangGraph workflow
│   │   ├── graph.py             # LangGraph state machine
│   │   ├── nodes.py             # Workflow nodes
│   │   └── state.py             # Agent state definition
│   ├── 📁 api/                   # FastAPI routes
│   │   └── routes.py            # API endpoints
│   ├── 📁 core/                  # Core configuration
│   │   ├── config.py            # Settings
│   │   ├── llm_factory.py       # LLM factory
│   │   ├── llm_factory_finetuned.py  # Fine-tuned LLM
│   │   └── llm_factory_ollama.py     # Ollama LLM
│   ├── 📁 rag/                   # RAG components
│   │   ├── embedder.py          # Text embedder
│   │   ├── embedder_openai.py   # OpenAI embedder
│   │   ├── ingest.py            # Text-only ingestion
│   │   ├── ingest_multimodal.py # Multimodal ingestion
│   │   ├── multimodal_embedder.py    # Multimodal embedder
│   │   ├── multimodal_retriever.py   # Multimodal retriever
│   │   └── retriever.py         # Text-only retriever
│   ├── 📁 utils/                 # Utilities
│   │   ├── cache.py             # Caching utilities
│   │   └── image_utils.py       # Image utilities
│   ├── 📁 vision/                # Computer vision
│   │   ├── detector.py          # Defect detection (CV + YOLO)
│   │   └── feature_extractor.py # Visual feature extraction
│   └── main.py                  # FastAPI application
```

---

## 🎨 Frontend Structure (`frontend/`)

```
frontend/
└── app.py                       # Gradio UI application
```

---

## 🧪 Tests Structure (`tests/`)

```
tests/
└── (unit and integration tests)
```

---

## 📋 Quick Navigation

### 🚀 Getting Started
1. Read: `README.md` (root)
2. Setup: `docs/guides/START_HERE.md`
3. Quick start: `docs/guides/QUICK_START.md`

### 🔧 Installation
1. Quick install: `scripts/setup/QUICK_INSTALL.bat`
2. Manual install: `scripts/setup/MANUAL_INSTALL.bat`
3. Setup guide: `docs/setup/SETUP_STEPS.md`

### 🏃 Running the Application
1. Start backend: `scripts/START_BACKEND.bat`
2. Start frontend: `scripts/START_FRONTEND.bat`
3. Or use launcher: `scripts/launch.bat`

### 🧪 Testing
1. Test detection: `scripts/testing/test_improved_detection.py`
2. Verify system: `scripts/testing/VERIFY_SYSTEM.bat`
3. Run all tests: `scripts/testing/run_tests.bat`

### 📚 Documentation
1. Architecture: `docs/architecture/SYSTEM_ARCHITECTURE.md`
2. Implementation: `docs/architecture/COMPLETE_SYSTEM_SUMMARY.md`
3. Verification: `docs/verification/`

### 🎓 Fine-tuning
1. Guide: `docs/guides/FINETUNE_GUIDE.md`
2. Notebook: `notebooks/Finetune_Mistral_Colab.ipynb`
3. Verification: `docs/verification/FINETUNED_LLM_VERIFICATION.md`

### 🔍 Troubleshooting
1. Setup issues: `docs/setup/`
2. CUDA issues: `docs/setup/CUDA_ISSUE_SOLUTION.md`
3. Network issues: `docs/setup/NETWORK_ISSUE_WORKAROUND.md`

---

## 📊 File Count Summary

| Category | Count | Location |
|----------|-------|----------|
| **Documentation** | 100+ | `docs/` |
| **Scripts** | 30+ | `scripts/` |
| **Images** | 7 | `images/` |
| **Notebooks** | 3 | `notebooks/` |
| **Backend Code** | 20+ | `backend/` |
| **Frontend Code** | 1 | `frontend/` |
| **Tests** | 15+ | `scripts/testing/` |
| **Data Files** | 10+ | `data/` |

---

## 🎯 Key Files

### Essential Documentation
- `README.md` - Main project README
- `PROJECT_DOCUMENTATION.md` - Comprehensive documentation
- `docs/QUICK_REFERENCE_CARD.md` - Quick reference
- `docs/architecture/SYSTEM_ARCHITECTURE.md` - System architecture

### Essential Scripts
- `scripts/launch.bat` - Main launcher
- `scripts/setup/QUICK_INSTALL.bat` - Quick installation
- `scripts/testing/test_improved_detection.py` - Test detection

### Essential Configuration
- `.env` - Environment configuration
- `requirements.txt` - Python dependencies
- `backend/app/core/config.py` - Application settings

---

## 📝 Notes

- All markdown documentation is now in `docs/` with organized subdirectories
- All images are in `images/` with test_outputs and debug subdirectories
- All scripts are in `scripts/` with setup, testing, and utilities subdirectories
- All notebooks are in `notebooks/`
- Backend and frontend code remain in their respective directories
- Data files remain in `data/` directory

---

**Last Updated:** May 31, 2026
**Organization Status:** ✅ Complete
