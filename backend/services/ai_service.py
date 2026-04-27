import os
from typing import Optional
from groq import Groq
from groq import APIConnectionError, RateLimitError, APIStatusError, APITimeoutError, AuthenticationError

from backend.config import Config


class AIServiceError(Exception):
    """Custom exception for AI service related errors."""
    pass


class AIService:
    """Service for interacting with the Groq AI API to generate text and summaries."""

    def __init__(
        self,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> None:
        """Initialize the AI service with configuration.

        Args:
            model: Optional model name override.
            temperature: Optional temperature override.
            max_tokens: Optional max tokens override.

        Raises:
            AIServiceError: If GROQ_API_KEY is not found in environment.
        """
        config = Config()
        api_key = config.GROQ_API_KEY
        if not api_key:
            raise AIServiceError("GROQ_API_KEY not found in environment")
        self.client = Groq(api_key=api_key)
        self.model = model or config.MODEL
        self.temperature = temperature or config.TEMPERATURE
        self.max_tokens = max_tokens or config.MAX_TOKENS

    def generate_summary(self, text: str, prompt: Optional[str] = None) -> str:
        """Generate a concise summary of the given text.

        Args:
            text: The input text to summarize.
            prompt: Optional custom prompt to guide the summary.

        Returns:
            The generated summary text.

        Raises:
            AIServiceError: If text is empty or API call fails.
        """
        if not text or not text.strip():
            raise AIServiceError("Empty text provided")

        if prompt is None:
            prompt = "Please summarize the following text concisely:"

        messages = [{"role": "user", "content": f"{prompt}\n\n{text}"}]
        return self._create_chat_completion(messages)

    def generate(self, prompt: str) -> str:
        """Generate text using a custom prompt.

        Args:
            prompt: The prompt describing what to generate.

        Returns:
            The generated text.

        Raises:
            AIServiceError: If prompt is empty or API call fails.
        """
        if not prompt or not prompt.strip():
            raise AIServiceError("Prompt is required")

        messages = [{"role": "user", "content": prompt}]
        return self._create_chat_completion(messages)

    def _create_chat_completion(self, messages: list[dict[str, str]]) -> str:
        """Create a chat completion using the configured model and parameters.

        Args:
            messages: List of message dictionaries with role and content.

        Returns:
            The generated content string.

        Raises:
            AIServiceError: If the API call fails.
        """
        try:
            chat_completion = self.client.chat.completions.create(
                messages=messages,
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                top_p=1,
                stream=False,
            )
            result = chat_completion.choices[0].message.content
            if result is None:
                raise AIServiceError("API returned empty response")
            return result
        except AuthenticationError as error:
            raise AIServiceError(f"Authentication failed: {error}")
        except RateLimitError as error:
            raise AIServiceError(f"Rate limit exceeded: {error}")
        except APITimeoutError as error:
            raise AIServiceError(f"Request timed out: {error}")
        except APIConnectionError as error:
            raise AIServiceError(f"Connection error: {error}")
        except APIStatusError as error:
            raise AIServiceError(f"API error ({error.status_code}): {error.message}")
        except Exception as error:
            # Check if it's a GroqError (base class that might not be caught by specific exceptions)
            if type(error).__name__ == "GroqError" or error.__class__.__module__.startswith("groq"):
                raise AIServiceError(f"Groq API error: {error}")
            raise AIServiceError(f"Unexpected error: {error}")
