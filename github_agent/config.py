"""
Configuration for GitHub Agent
"""

import os
from dataclasses import dataclass
from pathlib import Path

@dataclass
class LLMConfig:
    """LLM configuration for using Ollama with ministral-3b"""
    model_name: str = "llama3.2:3b"
    base_url: str = "http://localhost:11434"
    temperature: float = 0.3
    top_p: float = 0.9
    timeout: int = 300

@dataclass
class GitHubConfig:
    """GitHub configuration"""
    token: str = os.getenv("GITHUB_TOKEN", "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")
    owner: str = os.getenv("GITHUB_OWNER", "WildShrub")
    repo: str = os.getenv("GITHUB_REPO", "literate-chainsaw")
    api_base_url: str = "https://api.github.com"

@dataclass
class AgentConfig:
    """Agent configuration"""
    llm: LLMConfig = None
    github: GitHubConfig = None
    repo_path: str = "."
    verbose: bool = True
    
    def __post_init__(self):
        if self.llm is None:
            self.llm = LLMConfig()
        if self.github is None:
            self.github = GitHubConfig()

# Global config instance
CONFIG = AgentConfig()

def load_config(repo_path: str = ".") -> AgentConfig:
    """Load configuration"""
    CONFIG.repo_path = repo_path
    return CONFIG

def get_config() -> AgentConfig:
    """Get current configuration"""
    return CONFIG
