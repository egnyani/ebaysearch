from __future__ import annotations

import base64
from decimal import Decimal, ROUND_HALF_UP
import logging
from typing import Any, Protocol

import httpx

from app.core.config import Settings, get_settings
from app.schemas.ebay import EbaySearchInput, EbaySearchResult
from app.services.ebay_filters import apply_backend_filters, build_ebay_filter
from app.services.ebay_normalizer import (
    enrich_listing_with_item_detail,
    normalize_search_response,
)


logger = logging.getLogger(__name__)

EBAY_SCOPE = "https://api.ebay.com/oauth/api_scope"
EBAY_API_BASE_URLS = {
    "sandbox": "https://api.sandbox.ebay.com",
    "production": "https://api.ebay.com",
}
REQUIRED_EBAY_CREDENTIAL_ENV_VARS = ("EBAY_CLIENT_ID", "EBAY_CLIENT_SECRET")


class EbaySearchError(RuntimeError):
    """Base error for eBay search failures."""


class EbayCredentialsMissingError(EbaySearchError):
    """Raised when live eBay credentials are not configured."""


class EbayApiError(EbaySearchError):
    """Raised when eBay returns an error or malformed response."""


class EbaySearchClient(Protocol):
    def search(self, search: EbaySearchInput) -> EbaySearchResult:
        """Return normalized and backend-filtered search results."""


class EbayBrowseClient:
    """Small eBay Browse API client for watchlist-friendly search."""

    def __init__(
        self,
        settings: Settings | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.base_url = EBAY_API_BASE_URLS.get(
            self.settings.ebay_environment,
            EBAY_API_BASE_URLS["sandbox"],
        )
        self.http_client = http_client or httpx.Client(
            timeout=self.settings.ebay_request_timeout_seconds,
        )
        self._access_token: str | None = None

    def search(self, search: EbaySearchInput) -> EbaySearchResult:
        missing_credentials = _missing_credential_names(self.settings)
        if missing_credentials and self.settings.ebay_mock_fallback:
            logger.info(
                "Using deterministic eBay mock fallback environment=%s missing_env_vars=%s",
                self.settings.ebay_environment,
                ", ".join(missing_credentials),
            )
            return MockEbayBrowseClient().search(search)

        raw_response = self.search_raw(search)
        normalized = self._normalize_and_enrich(raw_response)
        filtered = apply_backend_filters(normalized, search)
        return EbaySearchResult(
            query=search,
            total=raw_response.get("total"),
            limit=raw_response.get("limit", search.limit),
            offset=raw_response.get("offset", search.offset),
            listings=filtered,
        )

    def search_raw(self, search: EbaySearchInput) -> dict[str, Any]:
        token = self._get_access_token()
        params: dict[str, Any] = {
            "q": search.keyword,
            "limit": str(search.limit),
            "offset": str(search.offset),
        }
        ebay_filter = build_ebay_filter(search)
        if ebay_filter is not None:
            params["filter"] = ebay_filter

        try:
            response = self.http_client.get(
                f"{self.base_url}/buy/browse/v1/item_summary/search",
                headers=self._browse_headers(token),
                params=params,
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            logger.warning("eBay search returned status %s", exc.response.status_code)
            raise EbayApiError("eBay search request failed") from exc
        except httpx.HTTPError as exc:
            logger.warning("eBay search request failed: %s", exc.__class__.__name__)
            raise EbayApiError("eBay search request failed") from exc
        except ValueError as exc:
            raise EbayApiError("eBay search returned invalid JSON") from exc

        if not isinstance(payload, dict):
            raise EbayApiError("eBay search returned an unexpected response")
        return payload

    def get_item_raw(self, item_id: str) -> dict[str, Any]:
        token = self._get_access_token()
        try:
            response = self.http_client.get(
                f"{self.base_url}/buy/browse/v1/item/{item_id}",
                headers=self._browse_headers(token),
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            logger.warning("eBay getItem returned status %s", exc.response.status_code)
            raise EbayApiError("eBay getItem request failed") from exc
        except httpx.HTTPError as exc:
            logger.warning("eBay getItem request failed: %s", exc.__class__.__name__)
            raise EbayApiError("eBay getItem request failed") from exc
        except ValueError as exc:
            raise EbayApiError("eBay getItem returned invalid JSON") from exc

        if not isinstance(payload, dict):
            raise EbayApiError("eBay getItem returned an unexpected response")
        return payload

    def _normalize_and_enrich(self, raw_response: dict[str, Any]) -> list:
        enriched = []
        for listing in normalize_search_response(raw_response):
            try:
                item_detail = self.get_item_raw(listing.ebay_item_id)
            except EbayApiError:
                logger.warning(
                    "Skipping eBay listing because item details could not be loaded"
                )
                continue
            enriched.append(enrich_listing_with_item_detail(listing, item_detail))
        return enriched

    def _browse_headers(self, token: str) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {token}",
            "X-EBAY-C-MARKETPLACE-ID": self.settings.ebay_marketplace_id,
            "X-EBAY-C-ENDUSERCTX": "contextualLocation=country=US",
        }

    def _get_access_token(self) -> str:
        if self._access_token is not None:
            return self._access_token
        missing_credentials = _missing_credential_names(self.settings)
        if missing_credentials:
            missing = ", ".join(missing_credentials)
            logger.warning(
                "eBay credentials missing for environment=%s missing_env_vars=%s",
                self.settings.ebay_environment,
                missing,
            )
            raise EbayCredentialsMissingError(
                f"Missing required eBay env vars for {self.settings.ebay_environment}: {missing}"
            )

        basic_token = base64.b64encode(
            f"{self.settings.ebay_client_id}:{self.settings.ebay_client_secret}".encode()
        ).decode()
        try:
            response = self.http_client.post(
                f"{self.base_url}/identity/v1/oauth2/token",
                headers={
                    "Authorization": f"Basic {basic_token}",
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                data={
                    "grant_type": "client_credentials",
                    "scope": EBAY_SCOPE,
                },
            )
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPStatusError as exc:
            logger.warning("eBay token request returned status %s", exc.response.status_code)
            raise EbayApiError("eBay token request failed") from exc
        except httpx.HTTPError as exc:
            logger.warning("eBay token request failed: %s", exc.__class__.__name__)
            raise EbayApiError("eBay token request failed") from exc
        except ValueError as exc:
            raise EbayApiError("eBay token response was invalid JSON") from exc

        access_token = payload.get("access_token")
        if not isinstance(access_token, str) or not access_token:
            raise EbayApiError("eBay token response did not include an access token")

        self._access_token = access_token
        return access_token


class StubEbayBrowseClient:
    """Test client that exercises normalization and backend filters without eBay credentials."""

    def __init__(
        self,
        raw_response: dict[str, Any],
        item_details: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        self.raw_response = raw_response
        self.item_details = item_details or {}

    def search(self, search: EbaySearchInput) -> EbaySearchResult:
        normalized = []
        for listing in normalize_search_response(self.raw_response):
            item_detail = self.item_details.get(listing.ebay_item_id)
            if item_detail is not None:
                listing = enrich_listing_with_item_detail(listing, item_detail)
            normalized.append(listing)
        filtered = apply_backend_filters(normalized, search)
        return EbaySearchResult(
            query=search,
            total=self.raw_response.get("total"),
            limit=self.raw_response.get("limit", search.limit),
            offset=self.raw_response.get("offset", search.offset),
            listings=filtered,
        )


class MockEbayBrowseClient:
    """Deterministic development fallback used only when live eBay credentials are absent."""

    def search(self, search: EbaySearchInput) -> EbaySearchResult:
        return StubEbayBrowseClient(
            raw_response=_mock_search_response(search),
            item_details=_mock_item_details(search),
        ).search(search)


def _missing_credential_names(settings: Settings) -> list[str]:
    missing: list[str] = []
    if not settings.ebay_client_id:
        missing.append("EBAY_CLIENT_ID")
    if not settings.ebay_client_secret:
        missing.append("EBAY_CLIENT_SECRET")
    return missing


def _mock_search_response(search: EbaySearchInput) -> dict[str, Any]:
    keyword = search.keyword.strip() or "saved search"
    fixed_price = _price_from_ceiling(search.max_price, Decimal("0.72"), Decimal("42.00"))
    auction_bid = _price_from_ceiling(search.max_price, Decimal("0.54"), Decimal("31.00"))
    import_price = _price_from_ceiling(search.max_price, Decimal("0.61"), Decimal("37.00"))
    condition = _mock_condition(search.desired_condition)

    items = [
        {
            "itemId": "mock-fixed-001",
            "title": f"{keyword.title()} - fixed price mock deal",
            "itemWebUrl": "https://www.ebay.com/itm/mock-fixed-001",
            "price": _money(fixed_price, search.currency),
            "condition": condition,
            "buyingOptions": ["FIXED_PRICE"],
            "itemLocation": {"country": "US", "stateOrProvince": "CA"},
            "seller": {
                "username": "mock-trusted-deals",
                "feedbackPercentage": "99.4",
                "feedbackScore": 1842,
            },
            "image": {"imageUrl": "https://i.ebayimg.com/images/g/mock-fixed/s-l500.jpg"},
        },
        {
            "itemId": "mock-auction-002",
            "title": f"{keyword.title()} - auction mock listing",
            "itemWebUrl": "https://www.ebay.com/itm/mock-auction-002",
            "price": _money(auction_bid, search.currency),
            "currentBidPrice": _money(auction_bid, search.currency),
            "bidCount": 7,
            "condition": condition,
            "buyingOptions": ["AUCTION"],
            "itemLocation": {"country": "US", "stateOrProvince": "NY"},
            "seller": {
                "username": "mock-auction-house",
                "feedbackPercentage": "98.8",
                "feedbackScore": 674,
            },
            "image": {"imageUrl": "https://i.ebayimg.com/images/g/mock-auction/s-l500.jpg"},
        },
        {
            "itemId": "mock-import-003",
            "title": f"{keyword.title()} - import fee mock listing",
            "itemWebUrl": "https://www.ebay.com/itm/mock-import-003",
            "price": _money(import_price, search.currency),
            "condition": condition,
            "buyingOptions": ["FIXED_PRICE"],
            "itemLocation": {"country": "US", "stateOrProvince": "WA"},
            "seller": {
                "username": "mock-global-shop",
                "feedbackPercentage": "99.1",
                "feedbackScore": 2380,
            },
            "image": {"imageUrl": "https://i.ebayimg.com/images/g/mock-import/s-l500.jpg"},
        },
    ]
    return {
        "total": len(items),
        "limit": search.limit,
        "offset": search.offset,
        "itemSummaries": items[: search.limit],
    }


def _mock_item_details(search: EbaySearchInput) -> dict[str, dict[str, Any]]:
    return {
        "mock-fixed-001": {
            "buyingOptions": ["FIXED_PRICE"],
            "itemLocation": {"country": "US", "stateOrProvince": "CA"},
            "shippingOptions": [
                {"shippingCost": _money(Decimal("0.00"), search.currency)}
            ],
        },
        "mock-auction-002": {
            "buyingOptions": ["AUCTION"],
            "itemLocation": {"country": "US", "stateOrProvince": "NY"},
            "currentBidPrice": _money(
                _price_from_ceiling(search.max_price, Decimal("0.54"), Decimal("31.00")),
                search.currency,
            ),
            "bidCount": 7,
            "shippingOptions": [
                {"shippingCost": _money(Decimal("8.95"), search.currency)}
            ],
        },
        "mock-import-003": {
            "buyingOptions": ["FIXED_PRICE"],
            "itemLocation": {"country": "US", "stateOrProvince": "WA"},
            "shippingOptions": [
                {
                    "shippingCost": _money(Decimal("5.50"), search.currency),
                    "importCharges": _money(Decimal("14.25"), search.currency),
                }
            ],
        },
    }


def _price_from_ceiling(
    max_price: Decimal | None,
    factor: Decimal,
    fallback: Decimal,
) -> Decimal:
    amount = fallback if max_price is None else Decimal(str(max_price)) * factor
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _mock_condition(desired_condition: str | None) -> str:
    if desired_condition == "new":
        return "Brand New"
    if desired_condition == "open_box":
        return "Open Box"
    return "Pre-owned"


def _money(amount: Decimal, currency: str) -> dict[str, str]:
    return {"value": f"{amount:.2f}", "currency": currency}
