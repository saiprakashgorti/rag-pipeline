from pathlib import Path
from typing import Optional
from pydantic import BaseModel
from dotenv import load_dotenv
import os
import yaml

class RetrievalConfig(BaseModel):
    top_k: int = 5
    strategy: str = "topk"  # or "mmr"

class LLMConfig(BaseModel):
    provider: str = "gemini"
    model: str = "gemini-1.5-flash"
    api_key: Optional[str] = None

class AppSettings(BaseModel):
    embedding_provider: str = "sentence_transformers"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_store: str = "chroma"
    chroma_path: str = "storage/chroma"
    chunker: str = "sentence"
    chunk_size: int = 600
    chunk_overlap: int = 80
    retrieval: RetrievalConfig = RetrievalConfig()
    llm: LLMConfig = LLMConfig()

def project_root() -> Path:
    # src/ -> project root
    return Path(__file__).resolve().parents[1]

def load_yaml_config() -> dict:
    cfg_path = project_root() / "configs" / "default.yaml"
    if not cfg_path.exists():
        return {}
    with cfg_path.open("r") as f:
        return yaml.safe_load(f) or {}

def get_settings() -> AppSettings:
    load_dotenv(project_root() / ".env")
    cfg_dict = load_yaml_config()
    settings = AppSettings(**cfg_dict)
    # Inject secrets from env
    settings.llm.api_key = os.getenv("GEMINI_API_KEY", settings.llm.api_key)
    return settings

# Convenience: module-level singleton
settings = get_settings()
