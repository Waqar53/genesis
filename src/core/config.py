"""
GENESIS Configuration Manager
Handles all configuration from YAML files and environment variables
"""

import os
import yaml
from pathlib import Path
from dotenv import load_dotenv
from dataclasses import dataclass, field
from typing import List, Optional
from loguru import logger

# Load environment variables
load_dotenv()


@dataclass
class VoiceConfig:
    """Voice interface configuration"""
    wake_word: str = "jarvis"
    stt_model: str = "base"
    stt_device: str = "auto"
    tts_provider: str = "edge"
    tts_voice: str = "en-US-GuyNeural"
    language: str = "en"
    noise_reduction: bool = True


@dataclass
class AIConfig:
    """AI brain configuration"""
    provider: str = "ollama"
    ollama_model: str = "llama3.1:8b"
    groq_model: str = "llama-3.1-70b-versatile"
    temperature: float = 0.1
    max_tokens: int = 2000


@dataclass
class VisionConfig:
    """Vision system configuration"""
    provider: str = "moondream"
    model: str = "vikhyatk/moondream2"
    ocr_engine: str = "easyocr"


@dataclass
class ExecutionConfig:
    """Execution settings"""
    human_like_delays: bool = True
    min_delay: float = 0.1
    max_delay: float = 0.5
    screenshot_on_error: bool = True
    max_retries: int = 3


@dataclass
class MemoryConfig:
    """Memory system configuration"""
    vector_db: str = "chromadb"
    embedding_model: str = "all-MiniLM-L6-v2"
    memory_path: str = "./data/memory"
    max_short_term: int = 50


@dataclass
class SecurityConfig:
    """Security settings"""
    require_confirmation: List[str] = field(default_factory=lambda: [
        "delete_files",
        "system_commands",
        "send_money"
    ])
    audit_log: bool = True


class Config:
    """Main configuration manager"""
    
    def __init__(self, config_path: str = "./config/config.yaml"):
        self.config_path = Path(config_path)
        self._load_config()
        
        # API Keys from environment (all optional for free stack)
        self.groq_api_key = os.getenv("GROQ_API_KEY", "")
        self.picovoice_key = os.getenv("PICOVOICE_ACCESS_KEY", "")
        
    def _load_config(self):
        """Load configuration from YAML"""
        config_data = {}
        
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config_data = yaml.safe_load(f) or {}
            except Exception as e:
                logger.warning(f"Could not load config file: {e}")
        
        # Initialize sub-configs with defaults
        self.voice = VoiceConfig(**config_data.get('voice', {}))
        self.ai = AIConfig(**config_data.get('ai', {}))
        self.vision = VisionConfig(**config_data.get('vision', {}))
        self.execution = ExecutionConfig(**config_data.get('execution', {}))
        self.memory = MemoryConfig(**config_data.get('memory', {}))
        self.security = SecurityConfig(**config_data.get('security', {}))
        
    def save_config(self):
        """Save current configuration to YAML"""
        config_data = {
            'voice': {k: v for k, v in self.voice.__dict__.items()},
            'ai': {k: v for k, v in self.ai.__dict__.items()},
            'vision': {k: v for k, v in self.vision.__dict__.items()},
            'execution': {k: v for k, v in self.execution.__dict__.items()},
            'memory': {k: v for k, v in self.memory.__dict__.items()},
            'security': {k: v for k, v in self.security.__dict__.items()},
        }
        
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            yaml.dump(config_data, f, default_flow_style=False)
            
    def validate(self) -> bool:
        """Validate configuration"""
        errors = []
        
        # Check if using Groq without API key
        if self.ai.provider == "groq" and not self.groq_api_key:
            errors.append("GROQ_API_KEY required when using Groq provider")
            
        # Create memory directory if needed
        memory_path = Path(self.memory.memory_path)
        if not memory_path.exists():
            memory_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created memory directory: {memory_path}")
            
        if errors:
            for error in errors:
                logger.error(f"Config error: {error}")
            return False
            
        return True
    
    def get_device(self) -> str:
        """Get the best available device (cuda/mps/cpu)"""
        import torch
        
        if self.voice.stt_device != "auto":
            return self.voice.stt_device
            
        if torch.cuda.is_available():
            return "cuda"
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            return "mps"  # Apple Silicon
        return "cpu"


# Global config instance
config = Config()
