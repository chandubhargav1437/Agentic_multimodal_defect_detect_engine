"""
backend/app/core/llm_factory_ollama.py
────────────────────────────────────────
Ollama LLM factory for local model inference.

Supports:
- Text-only models (Llama, Mistral, etc.)
- Vision models (LLaVA, BakLLaVA, etc.)
- Local inference with no API costs
"""

from functools import lru_cache
from typing import Optional

from langchain_community.llms import Ollama
from langchain_community.chat_models import ChatOllama
from loguru import logger

from app.core.config import settings


@lru_cache(maxsize=1)
def get_ollama_llm():
    """
    Get Ollama LLM instance (cached singleton).
    
    Returns:
        ChatOllama instance configured from settings
    """
    model_name = settings.ollama_model
    base_url = settings.ollama_base_url
    
    logger.info(f"Initializing Ollama LLM: {model_name} at {base_url}")
    
    try:
        llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=0.1,  # Low temperature for consistent diagnostic output
            num_predict=2048,  # Max tokens to generate
            num_ctx=4096,      # Context window
        )
        
        logger.success(f"Ollama LLM initialized: {model_name}")
        return llm
        
    except Exception as e:
        logger.error(f"Failed to initialize Ollama LLM: {e}")
        raise


def check_ollama_available() -> bool:
    """
    Check if Ollama is running and accessible.
    
    Returns:
        True if Ollama is available, False otherwise
    """
    try:
        import requests
        base_url = settings.ollama_base_url
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        return response.status_code == 200
    except Exception as e:
        logger.warning(f"Ollama not available: {e}")
        return False


def list_ollama_models() -> list:
    """
    List all available Ollama models.
    
    Returns:
        List of model names
    """
    try:
        import requests
        base_url = settings.ollama_base_url
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            models = [model["name"] for model in data.get("models", [])]
            logger.info(f"Available Ollama models: {models}")
            return models
        else:
            logger.warning("Failed to list Ollama models")
            return []
            
    except Exception as e:
        logger.error(f"Error listing Ollama models: {e}")
        return []


def is_vision_model(model_name: str) -> bool:
    """
    Check if the model supports vision (multimodal).
    
    Args:
        model_name: Name of the Ollama model
        
    Returns:
        True if model supports vision, False otherwise
    """
    vision_models = [
        "llava",
        "bakllava",
        "llava-llama3",
        "llava-phi3",
        "moondream",
    ]
    
    model_lower = model_name.lower()
    return any(vm in model_lower for vm in vision_models)


def get_recommended_models() -> dict:
    """
    Get recommended Ollama models for defect diagnosis.
    
    Returns:
        Dictionary with model recommendations
    """
    return {
        "vision": [
            "llava:13b",      # Best vision model (13B params)
            "llava:7b",       # Smaller vision model (7B params)
            "bakllava",       # Alternative vision model
            "llava-llama3",   # Latest Llama3-based vision
        ],
        "text": [
            "llama3:8b",      # Best general model (8B params)
            "mistral:7b",     # Fast and capable (7B params)
            "phi3:mini",      # Smallest capable model (3.8B params)
            "gemma:7b",       # Google's model (7B params)
        ],
        "current": settings.ollama_model,
    }


if __name__ == "__main__":
    # Test Ollama connection
    print("Testing Ollama connection...")
    
    if check_ollama_available():
        print("✅ Ollama is running")
        
        models = list_ollama_models()
        print(f"\n📦 Available models ({len(models)}):")
        for model in models:
            vision = "🖼️ VISION" if is_vision_model(model) else "📝 TEXT"
            print(f"  {vision} - {model}")
        
        print("\n💡 Recommended models:")
        recommendations = get_recommended_models()
        print(f"  Vision: {', '.join(recommendations['vision'])}")
        print(f"  Text: {', '.join(recommendations['text'])}")
        print(f"  Current: {recommendations['current']}")
        
    else:
        print("❌ Ollama is not running")
        print("\nTo start Ollama:")
        print("  1. Install: https://ollama.ai/download")
        print("  2. Run: ollama serve")
        print("  3. Pull a model: ollama pull llava:7b")
