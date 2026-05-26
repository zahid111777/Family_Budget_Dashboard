from abc import ABC, abstractmethod
from typing import Optional
import os
import logging

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    name: str = ""
    model: str = ""

    @abstractmethod
    def call(self, system_prompt: str, user_content: str) -> Optional[str]:
        pass

    @abstractmethod
    def is_available(self) -> bool:
        pass
