from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Cyber Threat Advisor"
    VERSION: str = "2.0.0"
    
    # ML Model Paths
    MODEL_PATH: str = "ml/model.pkl"
    VECTORIZER_PATH: str = "ml/vectorizer.pkl"
    
    # API Keys
    OPENAI_API_KEY: Optional[str] = None
    
    # Redis Config (Defaults to localhost)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    
    class Config:
        env_file = ".env"

settings = Settings()
