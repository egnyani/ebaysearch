from __future__ import annotations

import json
import logging
import re
from typing import Any

import httpx
from pydantic import ValidationError

from app.core.config import Settings, get_settings
from app.schemas.llm_parser import (
    LLMWatchlistParseCandidate,
    ParsedWatchlistFilters,
    WatchlistParseResponse,
)
from app.services.llm_prompts import (
    WATCHLIST_PARSE_INSTRUCTIONS,
    build_watchlist_parse_prompt,
)


logger = logging.getLogger(__name__)
OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"
DEEPINFRA_CHAT_COMPLETIONS_URL = "https://api.deepinfra.com/v1/openai/chat/completions"


class LLMParserError(RuntimeError):
    """Base error for query parser failures."""


class LLMCredentialsMissingError(LLMParserError):
    """Raised when no LLM API key is configured."""


class LLMInvalidResponseError(LLMParserError):
    """Raised when the LLM response cannot be validated."""


class LLMApiError(LLMParserError):
    """Raised when the LLM API request fails."""


class WatchlistQueryParser:
    """Parses natural-language watchlist requests into validated filters."""

    def __init__(
        self,
        settings: Settings | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.http_client = http_client or httpx.Client(
            timeout=self.settings.llm_request_timeout_seconds,
        )

    def parse(self, raw_query: str) -> WatchlistParseResponse:
        raw_payload = self._parse_with_llm(raw_query)
        candidate = self.validate_candidate(raw_payload)
        candidate = candidate.model_copy(update={"raw_query": raw_query.strip()})
        filters, defaults = apply_backend_defaults(candidate)
        return WatchlistParseResponse(
            filters=filters,
            raw_llm_response=raw_payload,
            used_backend_defaults=defaults,
        )

    def validate_candidate(self, raw_payload: dict[str, Any]) -> LLMWatchlistParseCandidate:
        try:
            return LLMWatchlistParseCandidate.model_validate(raw_payload)
        except ValidationError as exc:
            raise LLMInvalidResponseError("LLM parser output failed validation") from exc

    def _parse_with_llm(self, raw_query: str) -> dict[str, Any]:
        if not self.settings.llm_api_key:
            logger.warning(
                "LLM parser key is not configured provider=%s",
                self.settings.llm_provider,
            )
            raise LLMCredentialsMissingError("LLM API key is not configured")

        provider = self.settings.llm_provider.lower()
        if provider == "deepinfra":
            return self._parse_with_deepinfra(raw_query)
        if provider == "openai":
            return self._parse_with_openai(raw_query)

        logger.warning("Unsupported LLM provider configured provider=%s", provider)
        raise LLMApiError("Unsupported LLM provider configured")

    def _parse_with_openai(self, raw_query: str) -> dict[str, Any]:
        try:
            response = self.http_client.post(
                OPENAI_RESPONSES_URL,
                headers={
                    "Authorization": f"Bearer {self.settings.llm_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.settings.llm_model,
                    "instructions": WATCHLIST_PARSE_INSTRUCTIONS,
                    "input": build_watchlist_parse_prompt(raw_query),
                    "text": {
                        "format": {
                            "type": "json_schema",
                            "name": "watchlist_parse_candidate",
                            "strict": True,
                            "schema": _candidate_json_schema(),
                        }
                    },
                },
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            logger.warning(
                "LLM parser request returned provider=openai status=%s error_type=%s error_code=%s error_message=%s",
                exc.response.status_code,
                *_safe_provider_error(exc.response),
            )
            raise LLMApiError("LLM parser request failed") from exc
        except httpx.HTTPError as exc:
            logger.warning(
                "LLM parser request failed provider=openai error_class=%s",
                exc.__class__.__name__,
            )
            raise LLMApiError("LLM parser request failed") from exc
        except ValueError as exc:
            raise LLMInvalidResponseError("LLM parser returned invalid JSON") from exc

        output_text = _extract_output_text(payload)
        if output_text is None:
            logger.warning("LLM parser response missing output text")
            raise LLMInvalidResponseError("LLM parser response did not include output text")

        return _parse_json_object_from_text(output_text)

    def _parse_with_deepinfra(self, raw_query: str) -> dict[str, Any]:
        try:
            response = self.http_client.post(
                DEEPINFRA_CHAT_COMPLETIONS_URL,
                headers={
                    "Authorization": f"Bearer {self.settings.llm_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.settings.llm_model,
                    "messages": [
                        {
                            "role": "system",
                            "content": WATCHLIST_PARSE_INSTRUCTIONS,
                        },
                        {
                            "role": "user",
                            "content": build_watchlist_parse_prompt(raw_query),
                        },
                    ],
                    "temperature": 0,
                    "max_tokens": 700,
                },
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            logger.warning(
                "LLM parser request returned provider=deepinfra status=%s error_type=%s error_code=%s error_message=%s",
                exc.response.status_code,
                *_safe_provider_error(exc.response),
            )
            raise LLMApiError("LLM parser request failed") from exc
        except httpx.HTTPError as exc:
            logger.warning(
                "LLM parser request failed provider=deepinfra error_class=%s",
                exc.__class__.__name__,
            )
            raise LLMApiError("LLM parser request failed") from exc
        except ValueError as exc:
            raise LLMInvalidResponseError("LLM parser returned invalid JSON") from exc

        output_text = _extract_chat_completion_text(payload)
        if output_text is None:
            logger.warning("LLM parser response missing chat completion content")
            raise LLMInvalidResponseError("LLM parser response did not include content")

        return _parse_json_object_from_text(output_text)


def apply_backend_defaults(
    candidate: LLMWatchlistParseCandidate,
) -> tuple[ParsedWatchlistFilters, list[str]]:
    data = candidate.model_dump()
    defaults: list[str] = []

    for field, default in {
        "seller_rating_min": "98.00",
        "min_feedback_count": 100,
        "marketplace": "EBAY_US",
        "item_location_preference": "US_ONLY",
        "allow_import_charges": False,
        "buying_options": ["FIXED_PRICE"],
        "sort_preference": "best_match",
    }.items():
        if data.get(field) is None:
            data[field] = default
            defaults.append(field)

    return ParsedWatchlistFilters.model_validate(data), defaults


def _candidate_json_schema() -> dict[str, Any]:
    schema = LLMWatchlistParseCandidate.model_json_schema()
    # Strict Structured Outputs requires all properties to be present; nullable fields
    # carry null when the parser cannot infer a value.
    schema["required"] = list(schema.get("properties", {}).keys())
    _strip_defaults(schema)
    return schema


def _strip_defaults(value: Any) -> None:
    if isinstance(value, dict):
        value.pop("default", None)
        for child in value.values():
            _strip_defaults(child)
    elif isinstance(value, list):
        for child in value:
            _strip_defaults(child)


def _extract_output_text(payload: dict[str, Any]) -> str | None:
    if isinstance(payload.get("output_text"), str):
        return payload["output_text"]

    for item in payload.get("output", []) or []:
        if not isinstance(item, dict):
            continue
        for content in item.get("content", []) or []:
            if isinstance(content, dict) and content.get("type") == "output_text":
                text = content.get("text")
                if isinstance(text, str):
                    return text
    return None


def _extract_chat_completion_text(payload: dict[str, Any]) -> str | None:
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        return None

    first_choice = choices[0]
    if not isinstance(first_choice, dict):
        return None
    message = first_choice.get("message")
    if not isinstance(message, dict):
        return None
    content = message.get("content")
    if isinstance(content, str):
        return content
    return None


def _parse_json_object_from_text(output_text: str) -> dict[str, Any]:
    cleaned = _strip_json_markdown(output_text.strip())
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        fallback = _extract_braced_json_object(cleaned)
        if fallback is None:
            logger.warning("LLM parser output was not valid JSON")
            raise LLMInvalidResponseError("LLM parser output was not JSON") from exc
        try:
            parsed = json.loads(fallback)
        except json.JSONDecodeError as fallback_exc:
            logger.warning("LLM parser extracted JSON was not valid")
            raise LLMInvalidResponseError("LLM parser output was not JSON") from fallback_exc

    if not isinstance(parsed, dict):
        logger.warning("LLM parser output was not a JSON object")
        raise LLMInvalidResponseError("LLM parser output was not a JSON object")
    return parsed


def _strip_json_markdown(output_text: str) -> str:
    match = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", output_text, flags=re.DOTALL)
    if match:
        return match.group(1).strip()
    return output_text


def _extract_braced_json_object(output_text: str) -> str | None:
    start = output_text.find("{")
    end = output_text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    return output_text[start : end + 1]


def _safe_provider_error(response: httpx.Response) -> tuple[str | None, str | None, str | None]:
    try:
        payload = response.json()
    except ValueError:
        return None, None, _redact_secret_like_text(response.text[:300])

    error = payload.get("error") if isinstance(payload, dict) else None
    if not isinstance(error, dict):
        detail = payload.get("detail") if isinstance(payload, dict) else None
        safe_detail = _redact_secret_like_text(str(detail)[:300]) if detail else None
        return None, None, safe_detail

    error_type = _redact_secret_like_text(str(error.get("type"))) if error.get("type") else None
    error_code = _redact_secret_like_text(str(error.get("code"))) if error.get("code") else None
    message = error.get("message")
    safe_message = _redact_secret_like_text(str(message)[:300]) if message else None
    return error_type, error_code, safe_message


def _redact_secret_like_text(value: str) -> str:
    value = re.sub(r"sk-[A-Za-z0-9_-]+", "[redacted-openai-key]", value)
    value = re.sub(
        r"\b[A-Za-z0-9_-]{16}:[A-Za-z0-9_-]{24,}\b",
        "[redacted-telegram-token]",
        value,
    )
    value = re.sub(
        r"(Incorrect API key provided:\s*)[^.\s]+",
        r"\1[redacted-api-key]",
        value,
    )
    value = re.sub(r"Bearer\s+\S+", "Bearer [redacted]", value)
    return value
