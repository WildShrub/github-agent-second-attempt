"""
LLM interface for ministral-3b via Ollama
"""

import json
from typing import Optional
import requests
from config import get_config

class OllamaLLM:
    """Interface to Ollama with ministral-3b model"""
    
    def __init__(self):
        self.config = get_config()
        self.model = self.config.llm.model_name
        self.base_url = self.config.llm.base_url.rstrip("/")
        self.endpoint = f"{self.base_url}/api/generate"
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate text using Ollama
        
        Args:
            prompt: User prompt/message
            system_prompt: System context
            
        Returns:
            Generated text response
        """
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "temperature": self.config.llm.temperature,
            "top_p": self.config.llm.top_p,
            "stream": False
        }
        
        try:
            response = requests.post(
                self.endpoint,
                json=payload,
                timeout=self.config.llm.timeout
            )
            response.raise_for_status()
            result = response.json()
            return result.get("response", "").strip()
        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                f"Cannot connect to Ollama at {self.base_url}. "
                "Make sure Ollama is running: ollama serve"
            )
        except Exception as e:
            raise RuntimeError(f"LLM generation failed: {str(e)}")
    
    def generate_json(self, prompt: str, system_prompt: Optional[str] = None) -> dict:
        """
        Generate JSON response using LLM
        
        Args:
            prompt: User prompt/message
            system_prompt: System context
            
        Returns:
            Parsed JSON object
        """
        response = self.generate(prompt, system_prompt)
        
        # Try to extract JSON from response
        try:
            # First try direct parse
            return json.loads(response.strip())
        except json.JSONDecodeError:
            # Try to find JSON in response text using better regex
            import re
            
            # Look for JSON object/array with proper nesting
            json_pattern = r'(\{.*\}|\[.*\])'
            json_match = re.search(json_pattern, response, re.DOTALL)
            
            if json_match:
                json_str = json_match.group(1)
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    # Try to clean up common issues
                    cleaned = json_str.strip()
                    # Remove trailing commas before closing braces/brackets
                    cleaned = re.sub(r',(\s*[}\]])', r'\1', cleaned)
                    try:
                        return json.loads(cleaned)
                    except json.JSONDecodeError:
                        pass
            
            # If all else fails, show a truncated version of the response for debugging
            truncated = response[:500] + "..." if len(response) > 500 else response
            raise ValueError(f"Could not parse JSON from LLM response. Response starts with: {truncated}")
    
    def is_available(self) -> bool:
        """Check if Ollama is available"""
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=5
            )
            return response.status_code == 200
        except:
            return False

# Singleton instance
_llm_instance = None

def get_llm() -> OllamaLLM:
    """Get LLM instance"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = OllamaLLM()
    return _llm_instance
