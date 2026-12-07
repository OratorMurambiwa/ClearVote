"""Application configuration for the ClearVote backend."""

import math
import os


class ApplicationConfig:
    """Provide backend configuration from environment variables."""

    APP_NAME = "ClearVote API"
    APP_VERSION = "0.1.0"
    DEFAULT_ANALYSIS_TIMEOUT = 10.0
    DEVELOPMENT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"

    @staticmethod
    def get_environment() -> str:
        """Return the current application environment."""
        return os.getenv("CLEARVOTE_ENV", "development")

    @classmethod
    def get_allowed_origins(cls) -> list[str]:
        """Parse the origin allowlist, restricting wildcard use to development."""
        development = cls.get_environment() == "development"
        default = cls.DEVELOPMENT_ORIGINS if development else ""
        configured = os.getenv("CLEARVOTE_ALLOWED_ORIGIN", default)
        origins = [origin.strip() for origin in configured.split(",") if origin.strip()]
        if "*" in origins and not development:
            raise ValueError("Wildcard CORS requires the development environment.")
        return origins

    @classmethod
    def get_analysis_timeout(cls) -> float:
        """Return a positive, finite analysis deadline in seconds."""
        value = float(os.getenv("CLEARVOTE_ANALYSIS_TIMEOUT_SECONDS", cls.DEFAULT_ANALYSIS_TIMEOUT))
        if not math.isfinite(value) or value <= 0:
            raise ValueError("CLEARVOTE_ANALYSIS_TIMEOUT_SECONDS must be positive and finite.")
        return value
