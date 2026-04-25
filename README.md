# DealRadar AI

DealRadar AI is a personal deal monitoring tool that watches eBay listings for user-defined products, filters for trusted sellers, scores listings, and sends Telegram alerts when a meaningful deal appears.

## Project Structure

- `backend/` - FastAPI backend application
- `docs/` - product and build documentation
- `tasks/` - task tracker and lessons learned
- `AGENTS.md` - project operating instructions for Codex

## Backend

The FastAPI app entrypoint is `backend/app/main.py`.

Run locally after installing backend dependencies:

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Health check:

```text
GET /health
```

Watchlist API:

```text
POST   /watchlist
GET    /watchlist
GET    /watchlist/{watchlist_id}
PATCH  /watchlist/{watchlist_id}
POST   /watchlist/{watchlist_id}/pause
POST   /watchlist/{watchlist_id}/resume
DELETE /watchlist/{watchlist_id}
```

Until a real database connection is configured, watchlist routes use an in-memory store. Ownership is MVP-friendly: pass `X-User-Id` to scope requests, or omit it to use `DEFAULT_USER_ID`.

eBay search:

```text
GET /ebay/search?keyword=omega%20watch&max_price=500&desired_condition=used
```

Live calls require eBay credentials in the backend environment. Without credentials, this endpoint returns `503` instead of fake results. Search defaults to the US marketplace and US item location, supports fixed-price and auction listings, and blocks import-charge listings unless explicitly allowed.

Telegram notifications:

```text
POST /notifications/telegram/deal
```

Live sends require `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Without credentials, this endpoint returns `503` instead of pretending a notification was sent.

Scheduler:

```text
POST /scheduler/run-once
POST /scheduler/start
POST /scheduler/stop
GET  /scheduler/status
```

The local scheduler defaults to a 60-minute interval and does not autostart unless `SCHEDULER_AUTOSTART=true`.

LLM query parser:

```text
POST /llm/parse-watchlist
```

The parser converts natural-language watchlist requests into validated filters. It does not execute searches or make alert decisions.
