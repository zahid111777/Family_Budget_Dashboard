from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from schemas.llm import ProviderStatus, ProviderUpdate
from services.auth_service import get_current_user
from services.llm_service import get_available_providers
from services.encryption_service import encrypt_value
from typing import List

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("/providers", response_model=List[ProviderStatus])
def provider_status(current_user: User = Depends(get_current_user)):
    providers = get_available_providers()
    return [ProviderStatus(**p) for p in providers]


@router.put("/providers")
def update_providers(
    update: ProviderUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if update.groq_api_key is not None:
        current_user.encrypted_groq_key = encrypt_value(update.groq_api_key)
    if update.openrouter_api_key is not None:
        current_user.encrypted_openrouter_key = encrypt_value(update.openrouter_api_key)
    if update.openai_api_key is not None:
        current_user.encrypted_openai_key = encrypt_value(update.openai_api_key)
    if update.gemini_api_key is not None:
        current_user.encrypted_gemini_key = encrypt_value(update.gemini_api_key)
    if update.preferred_provider is not None:
        current_user.preferred_provider = update.preferred_provider

    db.commit()
    return {"message": "Provider settings updated"}


@router.post("/providers/test")
def test_providers(current_user: User = Depends(get_current_user)):
    from services.llm_service import call_llm
    try:
        result = call_llm("You are a test.", "Say 'Hello, Family Budget Dashboard is working!' in one sentence.")
        return {"status": "success", "provider": result["provider"], "model": result["model"], "response": result["content"]}
    except Exception as e:
        return {"status": "error", "message": str(e)}
