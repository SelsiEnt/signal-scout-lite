import os
from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    val = os.getenv(key)
    if not val:
        raise EnvironmentError(f"Required environment variable {key!r} is not set.")
    return val


class Config:
    anthropic_api_key: str = ""
    tavily_api_key: str = ""
    google_client_id: str = ""
    google_client_secret: str = ""
    google_token_path: str = ""
    google_sheet_id: str = ""
    max_iterations: int = 60
    log_level: str = "INFO"
    min_bookstores_per_region: int = 20

    def __init__(self) -> None:
        self.anthropic_api_key = _require("ANTHROPIC_API_KEY")
        self.tavily_api_key = _require("TAVILY_API_KEY")
        self.google_client_id = _require("GOOGLE_CLIENT_ID")
        self.google_client_secret = _require("GOOGLE_CLIENT_SECRET")
        self.google_token_path = os.getenv("GOOGLE_TOKEN_PATH", "credentials/token.json")
        self.google_sheet_id = _require("GOOGLE_SHEET_ID")
        self.max_iterations = int(os.getenv("AGENT_MAX_ITERATIONS", "60"))
        self.log_level = os.getenv("AGENT_LOG_LEVEL", "INFO")
        self.min_bookstores_per_region = int(
            os.getenv("AGENT_MIN_BOOKSTORES_PER_REGION", "20")
        )


config = Config()
