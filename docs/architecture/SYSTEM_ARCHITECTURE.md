# 🏗️ System Architecture - Defect Diagnostic Engine

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACE LAYER                               │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        GRADIO WEB UI                                  │  │
│  │  • Image Upload Component                                            │  │
│  │  • Text Query Input                                                  │  │
│  │  • Results Display (Annotated Image + Analysis)                     │  │
│  │  • Interactive Chat Interface                                        │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      │ HTTP/WebSocket
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          APPLICATION LAYER                                   │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                      LANGGRAPH AGENT ORCHESTRATOR                     │  │
│  │                                                                       │  │
│  │  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐            │  │
│  │  │   Node 1    │───▶│   Node 2    │───▶│   Node 3    │            │  │
│  │  │   Image     │    │   Query     │    │     RAG     │            │  │
│  │  │  Analyzer   │    │  Enhancer   │    │  Retriever  │            │  │
│  │  └─────────────┘    └─────────────┘    └─────────────┘            │  │
│  │         │                   │                   │                   │  │
│  │         └───────────────────┴───────────────────┘                   │  │
│  │                             │                                        │  │
│  │                             ▼                                        │  │
│  │                    ┌─────────────┐                                  │  │
│  │                    │   Node 4    │                                  │  │
│  │                    │  Decision   │                                  │  │
│  │                    │   Router    │                                  │  │
│  │                    └─────────────┘                                  │  │
│  │                      │         │                                    │  │
│  │           ┌──────────┘         └──────────┐                        │  │
│  │           ▼                                ▼                        │  │
│  │  ┌─────────────┐                  ┌─────────────┐                 │  │
│  │  │   Node 5    │                  │   Node 6    │                 │  │
│  │  │Clarification│                  │  Solution   │                 │  │
│  │  │   (Skip)    │                  │  Generator  │                 │  │
│  │  └─────────────┘                  └─────────────┘                 │  │
│  │                                           │                         │  │
│  └───────────────────────────────────────────┼─────────────────────────┘  │
└───────────────────────────────────────────────┼─────────────────────────────┘
                                                │
                                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            SERVICE LAYER                                     │
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│  │  VISION SERVICE  │  │   RAG SERVICE    │  │   LLM SERVICE    │         │
│  │                  │  │                  │  │                  │         │
│  │  • YOLOv8        │  │  • Embeddings    │  │  • GPT-4 Vision  │         │
│  │  • Detection     │  │  • FAISS Search  │  │  • Prompt Eng.   │         │
│  │  • Annotation    │  │  • Retrieval     │  │  • JSON Parse    │         │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘         │
│           │                     │                      │                    │
└───────────┼─────────────────────┼──────────────────────┼────────────────────┘
            │                     │                      │
            ▼                     ▼                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            DATA LAYER                                        │
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│  │   YOLO MODEL     │  │  FAISS INDEX     │  │  KNOWLEDGE BASE  │         │
│  │                  │  │                  │  │                  │         │
│  │  yolov8n.pt      │  │  index.faiss     │  │  defect_         │         │
│  │  (6.5 MB)        │  │  metadata.pkl    │  │  knowledge.json  │         │
│  │                  │  │  (40 vectors)    │  │  (8 categories)  │         │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘         │
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐                                │
│  │  EMBEDDING       │  │   CACHE DB       │                                │
│  │  CACHE           │  │                  │                                │
│  │                  │  │  cache.db        │                                │
│  │  .embed_cache/   │  │  (SQLite)        │                                │
│  └──────────────────┘  └──────────────────┘                                │
└─────────────────────────────────────────────────────────────────────────────┘
            │                     │                      │
            ▼                     ▼                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         EXTERNAL SERVICES                                    │
│                                                                              │
│  ┌──────────────────┐  ┌──────────────────┐                                │
│  │   OPENAI API     │  │  ULTRALYTICS     │                                │
│  │                  │  │                  │                                │
│  │  • GPT-4 Vision  │  │  • YOLOv8 Hub    │                                │
│  │  • Embeddings    │  │  • Model Repo    │                                │
│  └──────────────────┘  └──────────────────┘                                │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Component Interaction Flow

### 1. Image Upload & Processing

```
User Upload
    │
    ▼
┌─────────────────┐
│ Gradio Frontend │
└─────────────────┘
    │
    │ (PIL Image)
    ▼
┌─────────────────┐
│ Image Validator │
│ • Size check    │
│ • Quality check │
│ • Format check  │
└─────────────────┘
    │
    │ (Validated Image)
    ▼
┌─────────────────┐
│ Image Resizer   │
│ Max: 1280px     │
└─────────────────┘
    │
    │ (Resized Image)
    ▼
┌─────────────────┐
│ Bytes Converter │
└─────────────────┘
    │
    │ (image_bytes)
    ▼
  Agent State
```

### 2. Vision Detection Pipeline

```
image_bytes
    │
    ▼
┌─────────────────┐
│ YOLOv8 Loader   │
│ • Load model    │
│ • Cache model   │
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ YOLO Inference  │
│ • Detect objects│
│ • Get boxes     │
│ • Get labels    │
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ Draw Boxes      │
│ • Annotate img  │
│ • Add labels    │
└─────────────────┘
    │
    ├─────────────────┐
    │                 │
    ▼                 ▼
detections    annotated_image
```

### 3. RAG Pipeline

```
user_query + defect_label
    │
    ▼
┌─────────────────┐
│ Query Enhancer  │
│ (LLM)           │
└─────────────────┘
    │
    │ (enhanced_query)
    ▼
┌─────────────────┐
│ Embedding Gen   │
│ (OpenAI)        │
└─────────────────┘
    │
    │ (query_vector)
    ▼
┌─────────────────┐
│ FAISS Search    │
│ • Similarity    │
│ • Top-K         │
└─────────────────┘
    │
    │ (doc_ids + scores)
    ▼
┌─────────────────┐
│ Retrieve Docs   │
│ from metadata   │
└─────────────────┘
    │
    │ (retrieved_docs)
    ▼
┌─────────────────┐
│ Format Context  │
└─────────────────┘
    │
    │ (context_text)
    ▼
  Agent State
```

### 4. LangGraph Agent Flow

```
START
  │
  ▼
┌─────────────────┐
│ image_analyzer  │
│ • Run YOLOv8    │
│ • Get detections│
└─────────────────┘
  │
  ▼
┌─────────────────┐
│ query_enhancer  │
│ • Enhance query │
│ • Use LLM       │
└─────────────────┘
  │
  ▼
┌─────────────────┐
│ retriever       │
│ • Search FAISS  │
│ • Get docs      │
└─────────────────┘
  │
  ▼
┌─────────────────┐
│ decision        │
│ • Check conf    │
│ • Check docs    │
└─────────────────┘
  │
  │ (Always → generate)
  ▼
┌─────────────────┐
│ solution_gen    │
│ • GPT-4 Vision  │
│ • Analyze image │
│ • Generate JSON │
│ • Annotate img  │
└─────────────────┘
  │
  ▼
 END
```

### 5. Solution Generation

```
image_bytes + query + context
    │
    ▼
┌─────────────────┐
│ Build Prompt    │
│ • System prompt │
│ • User query    │
│ • Context docs  │
│ • Image (b64)   │
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ GPT-4 Vision    │
│ API Call        │
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ Parse JSON      │
│ • defect_type   │
│ • confidence    │
│ • root_cause    │
│ • remediation   │
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ Annotate Image  │
│ • Draw label    │
│ • Add conf      │
└─────────────────┘
    │
    ▼
  Final Result
```

---

## Data Flow Diagram

```
┌──────────┐
│  Image   │
│  Upload  │
└────┬─────┘
     │
     ▼
┌──────────┐     ┌──────────┐     ┌──────────┐
│  YOLOv8  │────▶│ Detects  │────▶│ Bboxes   │
│ Inference│     │ Objects  │     │ + Labels │
└──────────┘     └──────────┘     └────┬─────┘
                                        │
                                        ▼
┌──────────┐     ┌──────────┐     ┌──────────┐
│   User   │────▶│  Query   │────▶│ Enhanced │
│  Query   │     │ Enhancer │     │  Query   │
└──────────┘     └──────────┘     └────┬─────┘
                                        │
                                        ▼
                                  ┌──────────┐
                                  │ Embedding│
                                  │   Gen    │
                                  └────┬─────┘
                                       │
                                       ▼
┌──────────┐     ┌──────────┐     ┌──────────┐
│Knowledge │────▶│  FAISS   │────▶│Retrieved │
│   Base   │     │  Search  │     │   Docs   │
└──────────┘     └──────────┘     └────┬─────┘
                                        │
                                        ▼
                                  ┌──────────┐
                                  │  Format  │
                                  │ Context  │
                                  └────┬─────┘
                                       │
     ┌─────────────────────────────────┴─────────────────┐
     │                                                     │
     ▼                                                     ▼
┌──────────┐                                        ┌──────────┐
│  Image   │                                        │ Context  │
│  Bytes   │                                        │   Text   │
└────┬─────┘                                        └────┬─────┘
     │                                                   │
     └───────────────────┬───────────────────────────────┘
                         │
                         ▼
                   ┌──────────┐
                   │  GPT-4   │
                   │  Vision  │
                   └────┬─────┘
                        │
                        ▼
                   ┌──────────┐
                   │   JSON   │
                   │ Solution │
                   └────┬─────┘
                        │
                        ▼
                   ┌──────────┐
                   │ Annotate │
                   │  Image   │
                   └────┬─────┘
                        │
                        ▼
                   ┌──────────┐
                   │  Return  │
                   │  Result  │
                   └──────────┘
```

---

## Technology Stack

### Frontend
- **Gradio 4.x** - Web UI framework
- **PIL/Pillow** - Image processing
- **HTML/CSS** - Custom styling

### Backend
- **Python 3.10+** - Core language
- **FastAPI** - API framework (optional)
- **LangGraph** - Agent orchestration
- **LangChain** - LLM integration

### AI/ML
- **YOLOv8 (Ultralytics)** - Object detection
- **GPT-4 Vision (OpenAI)** - Multimodal LLM
- **OpenAI Embeddings** - Text embeddings
- **FAISS** - Vector similarity search

### Data Storage
- **JSON** - Knowledge base
- **FAISS Index** - Vector database
- **SQLite** - Embedding cache
- **Pickle** - Metadata storage

### Utilities
- **OpenCV** - Image processing
- **NumPy** - Numerical operations
- **Loguru** - Logging
- **python-dotenv** - Configuration

---

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    LOCAL DEPLOYMENT                      │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │  Windows Machine                                   │ │
│  │                                                    │ │
│  │  ┌──────────────┐      ┌──────────────┐         │ │
│  │  │   Python     │      │   Virtual    │         │ │
│  │  │   3.10+      │──────│   Env (venv) │         │ │
│  │  └──────────────┘      └──────────────┘         │ │
│  │                                                    │ │
│  │  ┌──────────────┐      ┌──────────────┐         │ │
│  │  │   Gradio     │      │   YOLOv8     │         │ │
│  │  │   Server     │      │   Model      │         │ │
│  │  │ Port: 7860   │      │   (Local)    │         │ │
│  │  └──────────────┘      └──────────────┘         │ │
│  │                                                    │ │
│  │  ┌──────────────┐      ┌──────────────┐         │ │
│  │  │   FAISS      │      │  Knowledge   │         │ │
│  │  │   Index      │      │    Base      │         │ │
│  │  │  (Local)     │      │   (Local)    │         │ │
│  │  └──────────────┘      └──────────────┘         │ │
│  └────────────────────────────────────────────────────┘ │
│                           │                             │
│                           │ HTTPS                       │
│                           ▼                             │
│                  ┌──────────────┐                       │
│                  │  OpenAI API  │                       │
│                  │  (External)  │                       │
│                  └──────────────┘                       │
└─────────────────────────────────────────────────────────┘
```

---

## Performance Characteristics

### Latency Breakdown

| Component | Typical Latency | Notes |
|-----------|----------------|-------|
| Image Upload | 100-500ms | Depends on image size |
| YOLOv8 Inference | 200-500ms | CPU-based |
| Query Enhancement | 1-2s | OpenAI API call |
| FAISS Search | 10-50ms | Very fast |
| GPT-4 Vision | 3-5s | Main bottleneck |
| Image Annotation | 50-100ms | Local processing |
| **Total** | **5-8s** | End-to-end |

### Scalability

- **Concurrent Users:** 1-5 (Gradio single-process)
- **Images/Hour:** ~450 (8s per image)
- **Storage:** ~100MB (models + data)
- **Memory:** ~2GB RAM (with models loaded)

---

## Security Considerations

1. **API Keys** - Stored in `.env`, not in code
2. **Input Validation** - Image size/format checks
3. **Rate Limiting** - Implicit via API quotas
4. **Data Privacy** - No data persistence (optional)
5. **SSL/TLS** - Disabled for local dev (can enable)

---

## Monitoring & Logging

```
┌─────────────────────────────────────────┐
│          LOGGING ARCHITECTURE            │
│                                         │
│  ┌───────────────────────────────────┐ │
│  │  Loguru Logger                    │ │
│  │  • INFO: Normal operations        │ │
│  │  • WARNING: Recoverable issues    │ │
│  │  • ERROR: Failures                │ │
│  │  • SUCCESS: Completions           │ │
│  └───────────────────────────────────┘ │
│                │                        │
│                ▼                        │
│  ┌───────────────────────────────────┐ │
│  │  Console Output                   │ │
│  │  • Colored output                 │ │
│  │  • Timestamps                     │ │
│  │  • Module names                   │ │
│  └───────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

---

## Future Enhancements

1. **Multi-user Support** - FastAPI + async
2. **Model Fine-tuning** - Custom YOLOv8 on defects
3. **Batch Processing** - Multiple images
4. **Export Reports** - PDF generation
5. **Analytics Dashboard** - Usage metrics
6. **Mobile App** - React Native frontend
7. **Cloud Deployment** - AWS/Azure/GCP
8. **Real-time Streaming** - WebSocket support

---

**Document Version:** 1.0  
**Last Updated:** 2026-05-29  
**Status:** Production-Ready
