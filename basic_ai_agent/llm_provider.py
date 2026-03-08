"""
LLM Provider abstraction for flexible model support.
Supports OpenAI, Ollama, or custom implementations.
"""

from abc import ABC, abstractmethod
from typing import Optional
import os
import json


class LLMProvider(ABC):
    """Base class for LLM providers"""
    
    @abstractmethod
    def send_message(self, message: str, system_prompt: Optional[str] = None) -> str:
        """
        Send a message to the LLM and get a response.
        
        Args:
            message: The user message
            system_prompt: Optional system instruction
            
        Returns:
            The LLM's response
        """
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI API provider"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize OpenAI provider.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Model name (default: gpt-3.5-turbo)
        """
        try:
            import openai
            self.openai = openai
        except ImportError:
            raise ImportError("openai package not installed. Install with: pip install openai")
        
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not provided and OPENAI_API_KEY not set")
        
        self.openai.api_key = self.api_key
        self.model = model
    
    def send_message(self, message: str, system_prompt: Optional[str] = None) -> str:
        """Send message to OpenAI API"""
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": message})
        
        response = self.openai.ChatCompletion.create(
            model=self.model,
            messages=messages,
            temperature=0.7
        )
        
        return response.choices[0].message.content


class OllamaProvider(LLMProvider):
    """Local Ollama provider"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "mistral-3:3b"):
        """
        Initialize Ollama provider.
        
        Args:
            base_url: Ollama server URL
            model: Model name (default: mistral)
        """
        try:
            import requests
            self.requests = requests
        except ImportError:
            raise ImportError("requests package not installed. Install with: pip install requests")
        
        self.base_url = base_url
        self.model = model
    
    def send_message(self, message: str, system_prompt: Optional[str] = None) -> str:
        """Send message to Ollama server"""
        prompt = message
        if system_prompt:
            prompt = f"{system_prompt}\n\n{message}"
        
        response = self.requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
            },
            timeout=120
        )
        
        response.raise_for_status()
        # Ollama's API may return different keys depending on version.
        # Try common keys and fall back to the raw JSON or text body.
        try:
            data = response.json()
        except ValueError:
            return response.text

        # Common response fields
        for key in ("response", "result", "text", "generated_text", "completion"):
            if key in data:
                return data[key]

        # Some responses include a 'choices' list similar to other APIs
        if isinstance(data, dict) and "choices" in data and isinstance(data["choices"], list) and data["choices"]:
            choice = data["choices"][0]
            if isinstance(choice, dict):
                for k in ("message", "text", "content", "response"):
                    if k in choice:
                        return choice[k]

        # As a last resort, return the full JSON string
        return json.dumps(data)


class MockProvider(LLMProvider):
    """Mock provider for testing (no API required)"""
    
    def send_message(self, message: str, system_prompt: Optional[str] = None) -> str:
        """Return a mock response"""
        return f"[Mock Response] I received: {message}"


def create_provider(provider_type: str = "mock", **kwargs) -> LLMProvider:
    """
    Factory function to create an LLM provider.
    
    Args:
        provider_type: "openai", "ollama", or "mock"
        **kwargs: Provider-specific arguments
        
    Returns:
        An LLMProvider instance
    """
    providers = {
        "openai": OpenAIProvider,
        "ollama": OllamaProvider,
        "mock": MockProvider,
    }
    
    if provider_type not in providers:
        raise ValueError(f"Unknown provider: {provider_type}. Choose from {list(providers.keys())}")
    
    return providers[provider_type](**kwargs)
