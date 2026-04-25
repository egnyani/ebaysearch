# Telegram Notifications

DealRadar AI sends deal alerts through the Telegram Bot API. The notification layer is separate from eBay search and expects already-processed listing data.

## Configuration

Required for live sends:

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

Optional:

- `TELEGRAM_REQUEST_TIMEOUT_SECONDS`, default `10`

Secrets are loaded through backend config and are not logged.

## Message Contents

Deal messages include:

- item title
- price
- seller rating and feedback count
- shipping cost
- whether import charges exist
- buying type
- current bid and bid count for auctions when available
- listing link
- short explanation

Messages use Telegram `sendMessage` with HTML formatting and disabled link previews.

The alert layout is intentionally scan-friendly:

- bold item title at the top
- short labeled fields for price, seller, shipping, import fees, and buying type
- auction-only bid fields when available
- short reason for the alert
- listing link at the bottom

## Duplicate Protection

Until `alerts_sent` is connected to the database, duplicate protection uses an in-memory registry:

- first alert for a listing can be sent
- repeat alert for the same listing at the same or worse amount is skipped
- lower amount for the same listing is treated as a `better_price` alert

This keeps the service ready for later comparison between already-seen deals and better deals.

## Manual Endpoint

```text
POST /notifications/telegram/deal
```

The request body is:

- `listing`: `NormalizedEbayListing`
- `explanation`: short alert explanation
- `alert_type`: defaults to `new_listing`

Responses:

- `200` with `status=sent` when Telegram accepts the message
- `200` with `status=skipped` when duplicate protection suppresses the alert
- `503` when Telegram credentials are missing
- `502` when Telegram returns an API/network error
