from decimal import Decimal

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.ebay import BuyingOption, EbaySearchInput, EbaySearchResult
from app.schemas.watchlist import WatchlistCondition
from app.services.ebay_client import (
    EbayApiError,
    EbayBrowseClient,
    EbayCredentialsMissingError,
)


router = APIRouter(prefix="/ebay", tags=["ebay"])


@router.get("/search", response_model=EbaySearchResult)
def search_ebay(
    keyword: str = Query(min_length=1),
    max_price: Decimal | None = Query(default=None, gt=0),
    currency: str = Query(default="USD", min_length=3, max_length=3),
    desired_condition: WatchlistCondition | None = None,
    min_seller_feedback_percent: Decimal = Query(default=Decimal("98.00"), ge=0, le=100),
    min_seller_feedback_count: int = Query(default=100, ge=0),
    buying_options: list[BuyingOption] | None = Query(default=None),
    require_item_location_country: bool = True,
    item_location_country: str = Query(default="US", min_length=2, max_length=2),
    allow_import_charges: bool = False,
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    search = EbaySearchInput(
        keyword=keyword,
        max_price=max_price,
        currency=currency,
        desired_condition=desired_condition,
        min_seller_feedback_percent=min_seller_feedback_percent,
        min_seller_feedback_count=min_seller_feedback_count,
        buying_options=buying_options or ["FIXED_PRICE", "AUCTION"],
        require_item_location_country=require_item_location_country,
        item_location_country=item_location_country,
        allow_import_charges=allow_import_charges,
        limit=limit,
        offset=offset,
    )

    try:
        return EbayBrowseClient().search(search)
    except EbayCredentialsMissingError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except EbayApiError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="eBay search request failed",
        ) from exc
