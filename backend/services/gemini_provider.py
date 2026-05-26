import os
import logging
import json
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

from services.llm_base import LLMProvider


class GeminiProvider(LLMProvider):
    name = "gemini"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        self.model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    def is_available(self) -> bool:
        return bool(self.api_key) and GENAI_AVAILABLE

    def call(self, system_prompt: str, user_content: str) -> Optional[str]:
        if not self.is_available():
            return None
        try:
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(
                self.model,
                system_instruction=system_prompt,
            )
            response = model.generate_content(user_content)
            return response.text
        except Exception as e:
            logger.error(f"Gemini error: {e}")
            return None
