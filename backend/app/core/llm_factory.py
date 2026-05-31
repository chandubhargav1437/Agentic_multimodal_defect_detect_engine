"""
backend/app/core/llm_factory.py
───────────────────────────────
Provider-agnostic LLM factory.
Returns a LangChain BaseChatModel so the rest of the code is decoupled
from the underlying provider.

Supported providers:
  - openai   → ChatOpenAI (gpt-4o, gpt-3.5-turbo, …)
  - anthropic → ChatAnthropic (claude-3-opus, …)
  - gemini   → ChatGoogleGenerativeAI (gemini-1.5-pro, …)
  - ollama   → ChatOllama (llama3, mistral, llava, …) - LOCAL, NO API COST
  - finetuned → Fine-tuned Mistral with LoRA adapters - LOCAL, NO API COST
"""

from functools import lru_cache
import ssl
import httpx

from langchain_core.language_models import BaseChatModel
from loguru import logger

from app.core.config import settings

# Disable SSL verification for network environments with certificate issues
ssl._create_default_https_context = ssl._create_unverified_context


@lru_cache(maxsize=1)
def get_llm() -> BaseChatModel:
    """Return a cached LLM instance based on settings.llm_provider."""
    provider = settings.llm_provider.lower()
    logger.info(f"Initialising LLM provider={provider!r}  model={settings.llm_model!r}")

    # Create HTTP client with SSL verification disabled
    http_client = httpx.Client(verify=False)

    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings.llm_model,
            api_key=settings.openai_api_key,
            temperature=0.2,
            http_client=http_client,
        )

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=settings.llm_model,
            api_key=settings.anthropic_api_key,
            temperature=0.2,
        )

    elif provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings.llm_model,
            google_api_key=settings.google_api_key,
            temperature=0.2,
        )

    elif provider == "ollama":
        from langchain_community.chat_models import ChatOllama

        logger.info(f"Using Ollama model: {settings.llm_model} at {settings.ollama_base_url}")
        logger.info("🚀 LOCAL INFERENCE - NO API COSTS!")
        
        return ChatOllama(
            model=settings.llm_model,
            base_url=settings.ollama_base_url,
            temperature=0.1,  # Low temperature for consistent diagnostic output
            num_predict=2048,  # Max tokens to generate
            num_ctx=4096,      # Context window
        )
    
    elif provider == "finetuned":
        from app.core.llm_factory_finetuned import get_finetuned_llm
        
        logger.info(f"Using fine-tuned Mistral model: {settings.llm_model}")
        logger.info("🎯 FINE-TUNED FOR WAFER DEFECTS - LOCAL INFERENCE - NO API COSTS!")
        
        # Return the fine-tuned model wrapped for LangChain compatibility
        return get_finetuned_llm()

    else:
        raise ValueError(
            f"Unknown LLM provider: {provider!r}. "
            "Choose 'openai', 'anthropic', 'gemini', 'ollama', or 'finetuned'."
        )
