"""Configuration de l'agent"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from datetime import datetime
import uuid

# Charge le .env depuis le répertoire parent
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)


def get_base_dir() -> Path:
    """Retourne le répertoire de base de l'agent"""
    return Path(__file__).parent


def get_workspace_dir() -> Path:
    """Retourne le répertoire workspace"""
    workspace = get_base_dir() / "workspace"
    workspace.mkdir(exist_ok=True)
    return workspace


def create_session_dir() -> Path:
    """Crée un nouveau répertoire de session"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_id = str(uuid.uuid4())[:8]
    session_name = f"session_{timestamp}_{session_id}"

    session_dir = get_workspace_dir() / session_name
    session_dir.mkdir(exist_ok=True)
    return session_dir


@dataclass
class Config:
    # OpenRouter
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_URL: str = "https://openrouter.ai/api/v1"
    MODEL: str = os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat")  # Modèle principal
    MODEL_FAST: str = os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat")  # Même modèle pour fast
    MODEL_PLANNER: str = os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat")  # Pour la planification

    # Ollama (backup)
    OLLAMA_URL: str = "http://100.68.221.26:11434"
    OLLAMA_MODEL: str = "qwen3:32b"
    OLLAMA_MODEL_VISION: str = "qwen3-vl:32b"

    # Recherche Web
    SERPER_API_KEY: str = os.getenv("SERPER_API_KEY", "")

    # Timeouts
    LLM_TIMEOUT: int = 300  # 5 minutes
    TERMINAL_TIMEOUT: int = 600  # 10 minutes
    WEB_TIMEOUT: int = 30

    # Agent
    MAX_RETRIES: int = 10
    MAX_RESEARCH_RESULTS: int = 5

    # Paths
    BASE_DIR: Path = field(default_factory=get_base_dir)
    WORKSPACE_DIR: Path = field(default_factory=get_workspace_dir)


config = Config()
