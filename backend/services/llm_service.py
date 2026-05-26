import logging
from typing import Optional
from services.groq_provider import GroqProvider
from services.openrouter_provider import OpenRouterProvider
from services.openai_provider import OpenAIProvider
from services.gemini_provider import GeminiProvider

logger = logging.getLogger(__name__)

# Priority: Groq → OpenRouter → Gemini → OpenAI
_providers = [
    GroqProvider(),
    OpenRouterProvider(),
    GeminiProvider(),
    OpenAIProvider(),
]


def get_available_providers():
    return [
        {"provider": p.name, "available": p.is_available(), "model": p.model}
        for p in _providers
    ]


def call_llm(system_prompt: str, user_content: str, preferred: Optional[str] = None) -> dict:
    """Call LLM with auto-fallback. Returns {"content": ..., "provider": ..., "model": ...}"""
    ordered = list(_providers)

    # Move preferred provider to front if specified
    if preferred:
        for i, p in enumerate(ordered):
            if p.name == preferred:
                ordered.insert(0, ordered.pop(i))
                break

    for provider in ordered:
        if not provider.is_available():
            continue
        logger.info(f"Trying LLM provider: {provider.name}")
        result = provider.call(system_prompt, user_content)
        if result:
            return {"content": result, "provider": provider.name, "model": provider.model}
        # Retry once on failure
        logger.info(f"Retrying {provider.name}...")
        result = provider.call(system_prompt, user_content)
        if result:
            return {"content": result, "provider": provider.name, "model": provider.model}

    raise Exception("All LLM providers failed. Please check your API keys.")
