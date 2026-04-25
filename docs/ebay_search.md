# eBay Search Integration

DealRadar AI uses the eBay Browse API as the primary search source. The MVP integration is intentionally split into three pieces:

- `backend/app/services/ebay_client.py` handles OAuth and raw Browse API calls.
- `backend/app/services/ebay_normalizer.py` converts raw eBay item summaries into internal listings.
- `backend/app/services/ebay_filters.py` applies backend-owned seller, price, currency, and condition rules.

The integration does not add scheduler logic, Telegram sending, or LLM search logic.

Search defaults to the US marketplace through `EBAY_MARKETPLACE_ID=EBAY_US`.

## Configuration

Live eBay calls require:

- `EBAY_CLIENT_ID`
- `EBAY_CLIENT_SECRET`

These are the eBay application credentials used for the OAuth client credentials flow. Do not use a user access token here.

Optional:

- `EBAY_ENVIRONMENT`, default `sandbox`
- `EBAY_MARKETPLACE_ID`, default `EBAY_US`
- `EBAY_REQUEST_TIMEOUT_SECONDS`, default `10`
- `EBAY_MOCK_FALLBACK`, defaults to `true` in development and `false` otherwise

If credentials are missing and mock fallback is enabled, the live client returns deterministic fake listings through the same normalizer and backend filter path. If mock fallback is disabled, missing credentials return an unavailable error instead of faking results.

## Application Token Flow

The backend mints an eBay application token when the live client first needs one:

1. Reads `EBAY_CLIENT_ID` and `EBAY_CLIENT_SECRET`.
2. Builds an HTTP Basic auth value from `client_id:client_secret`.
3. Sends `POST /identity/v1/oauth2/token` to the configured eBay environment.
4. Uses form data `grant_type=client_credentials`.
5. Requests scope `https://api.ebay.com/oauth/api_scope`.
6. Caches the returned `access_token` in the client instance and uses it for Browse API calls.

Missing credentials return a `503` with the missing env var names, for example:

```json
{"detail":"Missing required eBay env vars for sandbox: EBAY_CLIENT_ID, EBAY_CLIENT_SECRET"}
```

## Development Mock Fallback

`EBAY_MOCK_FALLBACK=true` lets local development proceed before eBay credentials are configured. The fallback is deterministic and includes:

- one trusted fixed-price listing with free shipping
- one trusted auction listing with `current_bid` and `bid_count`
- one import-fee listing that backend filters exclude by default unless `allow_import_charges=true`

The fallback does not remove or bypass the real eBay integration when credentials are present.

## Search Inputs

The search layer expects `EbaySearchInput`:

- `keyword`
- `max_price`
- `currency`
- `desired_condition`
- `min_seller_feedback_percent`
- `min_seller_feedback_count`
- `limit`
- `offset`
- `buying_options`, default `FIXED_PRICE` and `AUCTION`
- `require_item_location_country`, default `true`
- `item_location_country`, default `US`
- `allow_import_charges`, default `false`

These fields line up with watchlist processing needs. eBay-side filtering is used where practical for keyword, max price, currency, broad `new` or `used` condition filters, buying options, and US item location. Seller trust rules and import-charge handling remain backend filters.

The default behavior requires listings to be located in the US. A future watchlist setting can relax this by setting `require_item_location_country=false`.

## Normalized Listing Output

The search layer returns `NormalizedEbayListing`:

- `ebay_item_id`
- `title`
- `listing_url`
- `price`
- `currency`
- `condition`
- `seller_username`
- `seller_feedback_percent`
- `seller_feedback_count`
- `listing_status`
- `buying_options`
- `item_location_country`
- `item_location_region`
- `current_bid`
- `current_bid_currency`
- `bid_count`
- `shipping_cost`
- `shipping_currency`
- `import_charges`
- `import_charges_currency`
- `has_import_charges`
- `image_url`
- `raw_condition`

This shape is ready to map into `listings_seen`.

After search results are returned, the live client calls eBay Browse `getItem` for each candidate listing so shipping cost and import charges can be inspected before backend filters are applied. Listings with import charges are filtered out by default unless `allow_import_charges=true`.

Auction listings are supported through `buyingOptions`. When eBay provides auction data, normalized listings include `bid_count`, `current_bid`, and `current_bid_currency` for later scoring and notification text.

## Manual Endpoint

```text
GET /ebay/search
```

Example:

```text
/ebay/search?keyword=omega%20watch&max_price=500&desired_condition=used
```

Optional query parameters:

```text
buying_options=FIXED_PRICE&buying_options=AUCTION
require_item_location_country=true
item_location_country=US
allow_import_charges=false
```

Responses:

- `200` when live eBay credentials are configured and the Browse API request succeeds
- `200` with deterministic mock listings when credentials are missing and `EBAY_MOCK_FALLBACK=true`
- `503` when eBay credentials are missing and mock fallback is disabled
- `502` when eBay returns an API/network error
