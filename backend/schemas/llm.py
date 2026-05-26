from pydantic import BaseModel
from typing import Optional, List, Dict


class LLMRequest(BaseModel):
    system_prompt: str
    user_content: str


class LLMResponse(BaseModel):
    content: str
    provider: str
    model: str


class ProviderStatus(BaseModel):
    provider: str
    available: bool
    model: Optional[str] = None


class ProviderUpdate(BaseModel):
    groq_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    preferred_provider: Optional[str] = None


class QARequest(BaseModel):
    question: str


class InsightResponse(BaseModel):
    content: str
    provider: str
    insight_type: str
