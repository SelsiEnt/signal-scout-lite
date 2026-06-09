import os
from pathlib import Path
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
    gcp_service_account_path: str = ""
    google_sheet_id: str = ""
    max_iterations: int = 60
    log_level: str = "INFO"
    min_bookstores_per_region: int = 20

    def __init__(self) -> None:
        self.anthropic_api_key = _require("ANTHROPIC_API_KEY")
        self.tavily_api_key = _require("TAVILY_API_KEY")
        self.gcp_service_account_path = os.getenv(
            "GCP_SERVICE_ACCOUNT_PATH", "credentials/gcp-service-account.json"
        )
        self.google_sheet_id = _require("GOOGLE_SHEET_ID")
        self.max_iterations = int(os.getenv("AGENT_MAX_ITERATIONS", "60"))
        self.log_level = os.getenv("AGENT_LOG_LEVEL", "INFO")
        self.min_bookstores_per_region = int(
            os.getenv("AGENT_MIN_BOOKSTORES_PER_REGION", "20")
        )

    def credentials_path(self) -> Path:
        return Path(self.gcp_service_account_path)


config = Config()
