from fastapi import APIRouter, HTTPException, status

from app.schemas.llm_parser import WatchlistParseRequest, WatchlistParseResponse
from app.services.llm_parser import (
    LLMApiError,
    LLMCredentialsMissingError,
    LLMInvalidResponseError,
    WatchlistQueryParser,
)


router = APIRouter(prefix="/llm", tags=["llm"])


@router.post("/parse-watchlist", response_model=WatchlistParseResponse)
def parse_watchlist_request(payload: WatchlistParseRequest):
    try:
        return WatchlistQueryParser().parse(payload.raw_query)
    except LLMCredentialsMissingError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="LLM API key is not configured",
        ) from exc
    except LLMInvalidResponseError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="LLM parser returned invalid structured filters",
        ) from exc
    except LLMApiError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="LLM parser request failed",
        ) from exc
