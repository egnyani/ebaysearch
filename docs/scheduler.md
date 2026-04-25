# Scheduler

DealRadar AI uses a local MVP scheduler to run active watchlist checks on a fixed interval. It is intentionally single-process and local-dev friendly; distributed jobs can come later.

## Configuration

- `SCHEDULER_INTERVAL_MINUTES`, default `60`
- `SCHEDULER_AUTOSTART`, default `false`
- `SCHEDULER_SEARCH_LIMIT`, default `25`

Autostart is disabled by default so local development does not unexpectedly call eBay or Telegram.

## Processing Flow

Each scheduler run:

1. Loads active watchlist items.
2. Ensures validated `parsed_filters` exist; missing filters are generated through the LLM parser and saved to the watchlist record.
3. Builds watchlist-friendly `EbaySearchInput` from parsed filters.
4. Runs the eBay search service.
5. Uses the eBay service's normalized, enriched listings and backend filters.
6. Records each qualifying listing in the current `listings_seen` state store.
7. Scores listings with a small deterministic MVP scorer.
8. Checks alert history for duplicate alerts, better prices, and stronger listings.
9. Sends Telegram alerts only when the listing qualifies.
10. Records sent, skipped, and failed alert results in the current alert state store.
11. Marks the watchlist as checked in the current in-memory store.

One watchlist failure is logged and recorded in the run result without stopping the remaining watchlist items. One alert delivery failure is logged and recorded without stopping the remaining listings.

## API Controls

```text
POST /scheduler/run-once
POST /scheduler/start
POST /scheduler/stop
GET  /scheduler/status
```

Use `run-once` for manual testing. `start` launches the local interval loop in the current FastAPI process. `stop` requests shutdown.

## Current MVP Limits

- Watchlists, parsed filters, listings seen, and alert history are still stored in memory until the database session layer is added.
- Live eBay and Telegram calls require configured credentials.
- Auction listings are processed through the existing eBay normalized output; future scoring can tune auction frequency separately.
