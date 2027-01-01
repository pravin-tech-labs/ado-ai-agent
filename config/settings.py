from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "ADO AI Agent")
    app_version: str = os.getenv("APP_VERSION", "1.0.0")

    log_console_level: str = os.getenv("LOG_CONSOLE_LEVEL", "INFO")
    log_file_level: str = os.getenv("LOG_FILE_LEVEL", "DEBUG")
    log_file: str = os.getenv(
        "LOG_FILE",
        "logs/ado-ai-agent.log",
    )

    environment: str = os.getenv("ENVIRONMENT", "Development")

    github_token: str = os.getenv("GITHUB_TOKEN", "")
    github_repository: str = os.getenv("GITHUB_REPOSITORY", "")

    # LLM configuration
    llm_provider: str = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    ollama_base_url: str = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    )
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")


settings = Settings()