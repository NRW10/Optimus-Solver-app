import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "you-will-never-guess"
    DEBUG = os.environ.get("FLASK_ENV") == "development"
    API_URL = os.environ.get("API_URL")
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
    LLM_MODEL = os.environ.get("LLM_MODEL", "llama-3.3-70b-versatile")
    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
    FIREBASE_CREDENTIALS = os.environ.get("FIREBASE_CREDENTIALS")
    REDIS_URL = os.environ.get("REDIS_URL")
