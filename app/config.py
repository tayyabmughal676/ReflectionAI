"""
Configuration and environment setup for ReflectionAI.
"""

import os
from functools import lru_cache
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Load environment variables
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    langchain_api_key: str = os.getenv("LANGCHAIN_API_KEY", "")
    
    # LangSmith Tracing
    langchain_tracing_v2: str = "true"
    langchain_project: str = "Agentic Architecture - Reflection (Groq)"
    
    # Model Configuration
    model_name: str = "llama-3.1-8b-instant"
    model_temperature: float = 0.2
    
    # API Configuration
    api_title: str = "ReflectionAI API"
    api_description: str = "AI-powered code generation with self-reflection workflow"
    api_version: str = "0.1.0"
    
    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


def setup_environment():
    """Set up environment variables for LangChain tracing."""
    settings = get_settings()
    os.environ["LANGCHAIN_TRACING_V2"] = settings.langchain_tracing_v2
    os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project
    
    # Validate required keys
    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY not found. Please set it in .env file.")
    if not settings.langchain_api_key:
        print("Warning: LANGCHAIN_API_KEY not set. Tracing will be disabled.")
