import os
import sys
from typing import Optional
from groq import Groq, GroqError

# Try to load .env from project root
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_path = os.path.join(project_root, '.env')
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and '=' in line and not line.startswith('#'):
                key, val = line.split('=', 1)
                os.environ.setdefault(key.strip(), val.strip())

from backend.config import Config


class AIServiceError(Exception):
    pass


class AIService:
    def __init__(self, model: Optional[str] = None, temperature: Optional[float] = None, max_tokens: Optional[int] = None) -> None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise AIServiceError("GROQ_API_KEY not found in environment")
        self.client = Groq(api_key=api_key)
        self.model = model or Config.MODEL
        self.temperature = temperature or Config.TEMPERATURE
        self.max_tokens = max_tokens or Config.MAX_TOKENS

    def generate_summary(self, text: str, prompt: Optional[str] = None) -> str:
        if not text:
            raise AIServiceError("Empty text provided")

        if prompt is None:
            prompt = "Please summarize the following text concisely:"

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[{"role": "user", "content": f"{prompt}\n\n{text}"}],
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                top_p=1,
                stream=False,
            )
            return chat_completion.choices[0].message.content
        except GroqError as e:
            raise AIServiceError(f"Groq API error: {e}")
        except Exception as e:
            raise AIServiceError(f"Unexpected error: {e}")

    def generate(self, prompt: str) -> str:  # Generate with custom prompt
        if not prompt:
            raise AIServiceError("Prompt is required")

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                top_p=1,
                stream=False,
            )
            return chat_completion.choices[0].message.content
        except GroqError as e:
            raise AIServiceError(f"Groq API error: {e}")
        except Exception as e:
            raise AIServiceError(f"Unexpected error: {e}")