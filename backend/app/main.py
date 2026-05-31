"""
backend/app/main.py
────────────────────
FastAPI application entry point.

Run:
  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.api.routes import router
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(
        title="Agentic Multimodal Defect Diagnostic Engine",
        description=(
            "Upload a defect image and (optionally) a query. "
            "YOLOv8 detects the defect, bge-m3 + FAISS retrieves relevant knowledge, "
            "and a LangGraph agent generates a structured diagnostic report."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # ── CORS (allow Gradio frontend) ───────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Register routers ───────────────────────────────────────────────────
    app.include_router(router)

    @app.on_event("startup")
    async def startup_event():
        logger.info("Defect Diagnostic Engine starting …")
        logger.info(f"LLM provider: {settings.llm_provider} / {settings.llm_model}")
        logger.info(f"YOLO model: {settings.yolo_model_path}")

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
    )
