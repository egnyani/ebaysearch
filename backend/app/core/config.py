from dataclasses import dataclass
from functools import lru_cache
import os
from pathlib import Path
from uuid import UUID

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[3]
BACKEND_ROOT = Path(__file__).resolve().parents[2]
OPENAI_DEFAULT_MODEL = "gpt-4o-mini"
DEEPINFRA_DEFAULT_MODEL = "deepseek-ai/DeepSeek-V3"


def load_environment() -> None:
    """Load local env files without overriding already-exported variables."""

    for env_path in (
        PROJECT_ROOT / ".env",
        BACKEND_ROOT / ".env",
        PROJECT_ROOT / "src" / ".env",
    ):
        if env_path.exists():
            load_dotenv(env_path, override=False)


@dataclass(frozen=True)
class Settings:
    app_name: str = "DealRadar AI"
    app_env: str = "development"
    log_level: str = "INFO"
    database_url: str | None = None
    default_user_id: UUID = UUID("00000000-0000-0000-0000-000000000001")
    openai_api_key: str | None = None
    deepinfra_api_key: str | None = None
    llm_provider: str = "openai"
    llm_api_key: str | None = None
    llm_api_key_source: str | None = None
    llm_model: str = OPENAI_DEFAULT_MODEL
    llm_request_timeout_seconds: float = 20.0
    ebay_client_id: str | None = None
    ebay_client_secret: str | None = None
    ebay_environment: str = "sandbox"
    ebay_marketplace_id: str = "EBAY_US"
    ebay_request_timeout_seconds: float = 10.0
    ebay_mock_fallback: bool = True
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    telegram_request_timeout_seconds: float = 10.0
    scheduler_interval_minutes: int = 60
    scheduler_autostart: bool = False
    scheduler_search_limit: int = 25


@lru_cache
def get_settings() -> Settings:
    load_environment()
    app_env = os.getenv("APP_ENV", Settings.app_env)
    openai_api_key = os.getenv("OPENAI_API_KEY") or None
    deepinfra_api_key = os.getenv("DEEPINFRA_API_KEY") or None
    llm_provider = _load_llm_provider(openai_api_key, deepinfra_api_key)
    llm_api_key, llm_api_key_source = _load_llm_key(
        provider=llm_provider,
        openai_api_key=openai_api_key,
        deepinfra_api_key=deepinfra_api_key,
    )
    llm_model = _load_llm_model(llm_provider)

    return Settings(
        app_name=os.getenv("APP_NAME", Settings.app_name),
        app_env=app_env,
        log_level=os.getenv("LOG_LEVEL", Settings.log_level).upper(),
        database_url=os.getenv("DATABASE_URL") or None,
        default_user_id=UUID(
            os.getenv("DEFAULT_USER_ID", str(Settings.default_user_id))
        ),
        openai_api_key=openai_api_key,
        deepinfra_api_key=deepinfra_api_key,
        llm_provider=llm_provider,
        llm_api_key=llm_api_key,
        llm_api_key_source=llm_api_key_source,
        llm_model=llm_model,
        llm_request_timeout_seconds=float(
            os.getenv(
                "LLM_REQUEST_TIMEOUT_SECONDS",
                str(Settings.llm_request_timeout_seconds),
            )
        ),
        ebay_client_id=os.getenv("EBAY_CLIENT_ID") or None,
        ebay_client_secret=os.getenv("EBAY_CLIENT_SECRET") or None,
        ebay_environment=os.getenv("EBAY_ENVIRONMENT", Settings.ebay_environment).lower(),
        ebay_marketplace_id=os.getenv(
            "EBAY_MARKETPLACE_ID",
            Settings.ebay_marketplace_id,
        ),
        ebay_request_timeout_seconds=float(
            os.getenv(
                "EBAY_REQUEST_TIMEOUT_SECONDS",
                str(Settings.ebay_request_timeout_seconds),
            )
        ),
        ebay_mock_fallback=_load_bool(
            "EBAY_MOCK_FALLBACK",
            default=app_env.lower() == "development",
        ),
        telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN") or None,
        telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID") or None,
        telegram_request_timeout_seconds=float(
            os.getenv(
                "TELEGRAM_REQUEST_TIMEOUT_SECONDS",
                str(Settings.telegram_request_timeout_seconds),
            )
        ),
        scheduler_interval_minutes=int(
            os.getenv(
                "SCHEDULER_INTERVAL_MINUTES",
                str(Settings.scheduler_interval_minutes),
            )
        ),
        scheduler_autostart=os.getenv("SCHEDULER_AUTOSTART", "false").lower()
        in {"1", "true", "yes"},
        scheduler_search_limit=int(
            os.getenv(
                "SCHEDULER_SEARCH_LIMIT",
                str(Settings.scheduler_search_limit),
            )
        ),
    )


def _load_llm_provider(
    openai_api_key: str | None,
    deepinfra_api_key: str | None,
) -> str:
    explicit_provider = (os.getenv("LLM_PROVIDER") or "").strip().lower()
    if explicit_provider:
        return explicit_provider
    if deepinfra_api_key and not openai_api_key:
        return "deepinfra"
    return "openai"


def _load_llm_key(
    provider: str,
    openai_api_key: str | None,
    deepinfra_api_key: str | None,
) -> tuple[str | None, str | None]:
    llm_api_key = os.getenv("LLM_API_KEY") or None
    if provider == "deepinfra":
        if deepinfra_api_key:
            return deepinfra_api_key, "DEEPINFRA_API_KEY"
        if llm_api_key:
            return llm_api_key, "LLM_API_KEY"
        return None, None

    if llm_api_key:
        return llm_api_key, "LLM_API_KEY"
    if openai_api_key:
        return openai_api_key, "OPENAI_API_KEY"

    legacy_key = os.getenv("api_key")
    if legacy_key and legacy_key.startswith("sk-"):
        return legacy_key, "api_key"
    return None, None


def _load_llm_model(provider: str) -> str:
    configured_model = os.getenv("LLM_MODEL")
    if configured_model:
        return configured_model
    if provider == "deepinfra":
        return os.getenv("DEEPINFRA_MODEL", DEEPINFRA_DEFAULT_MODEL)
    return OPENAI_DEFAULT_MODEL


def _load_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}
