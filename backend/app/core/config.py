"""
backend/app/core/config.py
─────────────────────────
Centralised settings loaded from the .env file via pydantic-settings.
Any module can do:  from app.core.config import settings
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ── LLM ────────────────────────────────────────────────────────────────
    llm_provider: str = "openai"          # openai | anthropic | gemini | ollama
    llm_model: str = "gpt-4o"

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""
    
    # Ollama settings (for local models)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3:8b"  # Default Ollama model

    # ── Vision ─────────────────────────────────────────────────────────────
    yolo_model_path: str = "data/models/yolov8n.pt"
    yolo_confidence_threshold: float = 0.45
    yolo_iou_threshold: float = 0.45

    # ── RAG / FAISS ────────────────────────────────────────────────────────
    faiss_index_path: str = "data/faiss_index"
    knowledge_base_path: str = "data/knowledge_base/defect_knowledge.json"
    top_k_retrieval: int = 5
    retrieval_score_threshold: float = 0.45

    # ── Embedding ──────────────────────────────────────────────────────────
    embedding_model: str = "BAAI/bge-m3"
    embedding_cache_dir: str = "data/.embed_cache"

    # ── Agent ──────────────────────────────────────────────────────────────
    low_confidence_threshold: float = 0.40
    max_clarification_rounds: int = 2

    # ── API ────────────────────────────────────────────────────────────────
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # ── UI ─────────────────────────────────────────────────────────────────
    gradio_server_port: int = 7860
    gradio_share: bool = False

    model_config = SettingsConfigDict(
        env_file="../.env",  # .env is in parent directory
        env_file_encoding="utf-8",
        extra="ignore",
    )


# Singleton – import this everywhere
settings = Settings()
