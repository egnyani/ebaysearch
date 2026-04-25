# Build Log

## Template
### Date
### Change Summary
### Files Updated
### Verification
### Next Step

---

## 2026-04-21
### Change Summary
Initialized project planning documents for DealRadar AI.
Created repo level operating instructions for Codex.
Defined PRD, task tracking structure, lessons log, and build log.

### Files Updated
- AGENTS.md
- docs/prd.md
- tasks/todo.md
- tasks/lessons.md
- docs/build_log.md

### Verification
- Confirmed project scope is documented
- Confirmed task tracking structure exists
- Confirmed Codex instructions are centralized in AGENTS.md

### Next Step
Set up repository structure and backend foundation.

---

## 2026-04-21
### Change Summary
Corrected project documentation paths so required tracking files live in root-level `docs` and `tasks` directories.

### Files Updated
- docs/build_log.md
- tasks/lessons.md

### Verification
- Confirmed `docs/build_log.md` exists
- Confirmed `tasks/lessons.md` exists
- Confirmed nested `tasks/docs` and `tasks/tasks` directories were removed

### Next Step
Continue Phase 1 scaffolding with documentation paths aligned to AGENTS.md.

---

## 2026-04-21
### Change Summary
Aligned repository markdown documentation to the AGENTS.md-required structure, removed unrelated carryover markdown files, and normalized the task tracker format.

### Files Updated
- tasks/todo.md
- docs/build_log.md
- logic3_dashboard_structure.md (removed)
- logic3_dashboard_analysis_spec.md (removed)

### Verification
- Confirmed required files exist at:
  - `docs/prd.md`
  - `docs/build_log.md`
  - `tasks/todo.md`
  - `tasks/lessons.md`
- Confirmed `project-structure.md` remains in place per request
- Confirmed removed Logic3 markdown files no longer exist
- Confirmed no app code files were modified

### Next Step
Begin Phase 1 repository/application scaffolding only when explicitly requested.

---

## 2026-04-21
### Change Summary
Completed Task 1 repository cleanup and documentation alignment, then completed Task 2 backend foundation with a minimal FastAPI scaffold.

### Files Updated
- .gitignore
- README.md
- project-structure.md
- tasks/todo.md
- docs/build_log.md
- backend/.env.example
- backend/requirements.txt
- backend/app/main.py
- backend/app/api/router.py
- backend/app/api/routes/health.py
- backend/app/core/config.py
- backend/app/core/logging.py

### Verification
- Confirmed required docs remain at `docs/build_log.md`, `docs/prd.md`, `tasks/todo.md`, and `tasks/lessons.md`
- Confirmed `src/.env` was not moved or deleted
- Ran `python3 -m compileall app` from `backend`
- Called `GET /health` with FastAPI `TestClient` and received status `200` with `{"status": "ok", "service": "DealRadar AI", "environment": "development"}`

### Next Step
Begin Task 3 database setup when ready.

---

## 2026-04-21
### Change Summary
Completed Task 3 database setup with a migration-ready Supabase Postgres schema and a schema reference document. No live database connection was configured or attempted.

### Files Updated
- backend/.env.example
- backend/app/core/config.py
- backend/db/migrations/0001_initial_schema.sql
- docs/database_schema.md
- project-structure.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Confirmed the migration defines `users`, `watchlist`, `listings_seen`, and `alerts_sent`
- Confirmed foreign key relationships from watchlist, listing, and alert records back to users and parent records
- Ran `python3 -m compileall app` from `backend`
- Imported backend settings and confirmed `DATABASE_URL` is optional and unset by default
- Called `GET /health` with FastAPI `TestClient` and received status `200`
- Did not connect to or mutate a real database

### Next Step
Begin Task 4 database models, using the schema fields as the contract for backend data definitions.

---

## 2026-04-21
### Change Summary
Realigned the remaining implementation sequence so database models come before watchlist CRUD, followed by eBay integration, Telegram notifications, scheduler work, and LLM parsing.

### Files Updated
- tasks/todo.md
- docs/build_log.md

### Verification
- Confirmed Task 4 is now Database Models
- Confirmed Watchlist CRUD API is listed before eBay integration
- Confirmed eBay integration now includes the MVP hard filtering work

### Next Step
Start Task 4 database models.

---

## 2026-04-21
### Change Summary
Completed Task 4 database models by adding SQLAlchemy ORM definitions that mirror the MVP Supabase Postgres migration without creating a live database connection.

### Files Updated
- backend/requirements.txt
- backend/app/db/__init__.py
- backend/app/db/base.py
- backend/app/models/__init__.py
- backend/app/models/user.py
- backend/app/models/watchlist.py
- backend/app/models/listing_seen.py
- backend/app/models/alert_sent.py
- docs/database_schema.md
- project-structure.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Ran `python3 -m compileall app` from `backend`
- Imported `app.models` and confirmed SQLAlchemy metadata includes `alerts_sent`, `listings_seen`, `users`, and `watchlist`
- Ran SQLAlchemy `configure_mappers()` successfully
- Called `GET /health` with FastAPI `TestClient` and received status `200`
- Did not connect to or mutate a real database

### Next Step
Begin Task 5 Watchlist CRUD API using these models and the existing migration constraints.

---

## 2026-04-21
### Change Summary
Completed Task 5 Watchlist CRUD API with FastAPI routes, Pydantic request/response schemas, simple MVP ownership, and temporary in-memory storage until a real database connection is configured.

### Files Updated
- backend/.env.example
- backend/app/api/deps.py
- backend/app/api/router.py
- backend/app/api/routes/watchlist.py
- backend/app/core/config.py
- backend/app/schemas/__init__.py
- backend/app/schemas/watchlist.py
- backend/app/services/__init__.py
- backend/app/services/watchlist_store.py
- README.md
- project-structure.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Ran `python3 -m compileall app` from `backend`
- Ran SQLAlchemy `configure_mappers()` successfully
- Called `GET /health` with FastAPI `TestClient` and received status `200`
- Verified `POST /watchlist` returns `201`
- Verified duplicate watchlist names for the same user return `409`
- Verified `GET /watchlist`, `GET /watchlist/{watchlist_id}`, and `PATCH /watchlist/{watchlist_id}` return expected data
- Verified `POST /watchlist/{watchlist_id}/pause` and `/resume` update `is_active`
- Verified `DELETE /watchlist/{watchlist_id}` returns `204`
- Verified missing watchlist reads return `404`
- Did not connect to or mutate a real database

### Next Step
Begin Task 6 eBay Search Integration, using watchlist records as the source for eBay query, price, condition, and seller trust filters.

---

## 2026-04-21
### Change Summary
Added dotenv-based environment loading to backend config and exposed LLM/OpenAI API key settings without using them.

### Files Updated
- backend/.env.example
- backend/app/core/config.py
- backend/requirements.txt
- docs/build_log.md

### Verification
- Ran `python3 -m compileall app` from `backend`
- Confirmed config loads local env files and reports an OpenAI/LLM key as present without printing the secret
- Confirmed `DATABASE_URL` remains optional and unset
- Called `GET /health` with FastAPI `TestClient` and received status `200`

### Next Step
Continue with Task 6 eBay Search Integration.

---

## 2026-04-21
### Change Summary
Reviewed the repeated Task 5 Watchlist CRUD API request against the current repository state and confirmed the existing implementation already satisfies the requested operations without recreating duplicate files.

### Files Updated
- docs/build_log.md

### Verification
- Confirmed `tasks/todo.md` already marks Task 5 as done
- Confirmed watchlist routes are registered in `backend/app/api/router.py`
- Confirmed schemas and temporary watchlist storage already exist
- Ran `python3 -m compileall app` from `backend`
- Ran SQLAlchemy `configure_mappers()` successfully
- Called `GET /health` with FastAPI `TestClient` and received status `200`
- Re-tested create, list, get, update, pause, resume, delete, duplicate-name conflict, inactive filtering, and missing-item behavior

### Next Step
Begin Task 6 eBay Search Integration.

---

## 2026-04-21
### Change Summary
Completed Task 6 eBay Search Integration with a reusable eBay Browse API client, credential-aware live search route, stub-friendly test path, raw response normalization, and backend-owned listing filters.

### Files Updated
- backend/.env.example
- backend/requirements.txt
- backend/app/api/router.py
- backend/app/api/routes/ebay.py
- backend/app/core/config.py
- backend/app/schemas/ebay.py
- backend/app/services/ebay_client.py
- backend/app/services/ebay_filters.py
- backend/app/services/ebay_normalizer.py
- docs/ebay_search.md
- README.md
- project-structure.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Reviewed official eBay Browse API and OAuth docs for endpoint, OAuth scope, marketplace header, and filter syntax
- Ran `python3 -m compileall app` from `backend`
- Ran SQLAlchemy `configure_mappers()` successfully
- Called `GET /health` with FastAPI `TestClient` and received status `200`
- Called `GET /ebay/search` without eBay credentials and confirmed it returns `503` instead of fake live results
- Ran stubbed eBay search with raw item summary data and confirmed normalization returns `NormalizedEbayListing`
- Confirmed backend filters remove listings below seller feedback thresholds
- Confirmed eBay filter generation includes price, currency, and broad condition filters where supported
- Re-tested watchlist create/list endpoints after route registration
- Did not add scheduler logic, Telegram sending, or LLM search logic

### Next Step
Begin Task 7 Telegram Notifications.

---

## 2026-04-21
### Change Summary
Extended the eBay integration design for US-default search behavior, item-detail enrichment, import-charge filtering, and auction listing support.

### Files Updated
- backend/app/api/routes/ebay.py
- backend/app/schemas/ebay.py
- backend/app/services/ebay_client.py
- backend/app/services/ebay_filters.py
- backend/app/services/ebay_normalizer.py
- docs/ebay_search.md
- README.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Confirmed search input defaults to `buying_options=["FIXED_PRICE", "AUCTION"]`
- Confirmed eBay filter generation includes `itemLocationCountry:US`
- Confirmed the live client calls Browse `getItem` for item-detail enrichment before backend filters are applied
- Confirmed normalized auction listings include `bid_count`, `current_bid`, and `current_bid_currency`
- Confirmed normalized listings include shipping and import-charge fields from item details
- Confirmed stubbed search filters out import-charge listings by default and includes them when `allow_import_charges=true`
- Confirmed missing live eBay credentials still return `503`
- Ran `python3 -m compileall app` from `backend`

### Next Step
Begin Task 7 Telegram Notifications.

---

## 2026-04-21
### Change Summary
Completed Task 7 Telegram Notifications with a reusable Telegram Bot API service, formatted deal alerts, credential-aware route behavior, and temporary duplicate-alert suppression.

### Files Updated
- backend/.env.example
- backend/app/api/router.py
- backend/app/api/routes/notifications.py
- backend/app/core/config.py
- backend/app/schemas/notification.py
- backend/app/services/alert_registry.py
- backend/app/services/telegram_notifications.py
- docs/telegram_notifications.md
- README.md
- project-structure.md
- tasks/lessons.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Reviewed official Telegram Bot API `sendMessage` docs for endpoint shape, HTML parse mode, and link preview options
- Ran `python3 -m compileall app` from `backend`
- Ran SQLAlchemy `configure_mappers()` successfully
- Called `GET /health` with FastAPI `TestClient` and received status `200`
- Called `POST /notifications/telegram/deal` without Telegram credentials and confirmed it returns `503`
- Verified mocked Telegram `sendMessage` returns `status=sent` and captures `message_id`
- Verified duplicate same-listing alert returns `status=skipped`
- Verified a lower amount for the same listing sends as `better_price`
- Verified formatted auction messages include current bid and bid count
- Verified HTML escaping for listing titles and that bot token is not sent in the JSON body
- Did not send a real Telegram message

### Next Step
Begin Task 8 Scheduler by connecting watchlist items, eBay search results, and Telegram notification decisions in a non-spamming processing loop.

---

## 2026-04-21
### Change Summary
Refined Telegram alert formatting after confirming Telegram credentials work, keeping alerts scan-friendly and still separate from eBay search logic.

### Files Updated
- backend/app/services/telegram_notifications.py
- docs/telegram_notifications.md
- docs/build_log.md

### Verification
- Confirmed backend config detects `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` without printing values
- Ran `python3 -m compileall app` from `backend`
- Verified mocked Telegram send returns `status=sent`
- Verified formatted alert has a bold title, short labeled sections, auction bid fields, listing link, and reason
- Verified bot token is not included in the JSON request body
- Did not send an additional live Telegram message

### Next Step
Begin Task 8 Scheduler.

---

## 2026-04-21
### Change Summary
Re-reviewed the repeated Task 7 Telegram Notifications request against the current repository state and confirmed the existing service already satisfies the requested reusable notification design.

### Files Updated
- docs/build_log.md

### Verification
- Confirmed `tasks/todo.md` already marks Task 7 as done
- Confirmed config detects `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` without printing values
- Confirmed Telegram service is separate from eBay search logic
- Ran `python3 -m compileall app` from `backend`
- Ran SQLAlchemy `configure_mappers()` successfully
- Called `GET /health` with FastAPI `TestClient` and received status `200`
- Verified mocked Telegram send returns `status=sent`
- Verified duplicate same-listing alert returns `status=skipped`
- Verified formatted message includes title, price, seller rating, shipping, import fee status, buying type, auction bid fields, listing link, and reason
- Verified bot token is not included in the JSON request body
- Did not send an additional live Telegram message

### Next Step
Begin Task 8 Scheduler.

---

## 2026-04-21
### Change Summary
Completed Task 8 Scheduler with a local interval runner, manual scheduler controls, and a watchlist processing orchestration layer that composes existing eBay and Telegram services.

### Files Updated
- backend/.env.example
- backend/app/api/router.py
- backend/app/api/routes/scheduler.py
- backend/app/core/config.py
- backend/app/main.py
- backend/app/schemas/scheduler.py
- backend/app/services/scheduler.py
- backend/app/services/watchlist_processor.py
- docs/scheduler.md
- README.md
- project-structure.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Ran `python3 -m compileall app` from `backend`
- Ran SQLAlchemy `configure_mappers()` successfully
- Called `GET /health` with FastAPI `TestClient` and received status `200`
- Called `GET /scheduler/status` with FastAPI `TestClient` and received status `200`
- Called `POST /scheduler/run-once` with no watchlists and received a successful empty run
- Ran a stubbed processor with active and inactive watchlists and confirmed only active watchlists were searched
- Confirmed one failing watchlist records an error without stopping the remaining run
- Confirmed processed listings are passed to the Telegram notification service boundary
- Did not send live eBay requests or Telegram messages during scheduler verification

### Next Step
Begin Task 9 LLM Query Parser.

---

## 2026-04-21
### Change Summary
Completed Task 9 LLM Query Parser with a reusable parser service, strict structured-output schema, backend default normalization, validation, and a manual parse endpoint.

### Files Updated
- backend/.env.example
- backend/app/api/router.py
- backend/app/api/routes/llm.py
- backend/app/core/config.py
- backend/app/schemas/llm_parser.py
- backend/app/services/llm_parser.py
- backend/app/services/llm_prompts.py
- docs/llm_query_parser.md
- README.md
- project-structure.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Reviewed official OpenAI docs for Responses API structured outputs and JSON schema response format
- Ran `python3 -m compileall app` from `backend`
- Ran SQLAlchemy `configure_mappers()` successfully
- Called `GET /health` with FastAPI `TestClient` and received status `200`
- Confirmed backend config detects an LLM key without printing the secret
- Verified mocked OpenAI Responses API call uses `text.format.type=json_schema`
- Verified parser returns validated filters for `charlotte tilbury powder under 30 new only`
- Verified backend overrides `raw_query` with the original user input
- Verified backend defaults for seller rating, feedback count, US marketplace, import charges, buying options, and sort preference
- Verified unsupported extra fields are rejected instead of silently accepted
- Verified missing LLM key raises a safe parser error
- Verified `POST /llm/parse-watchlist` route wiring with a fake parser and no live OpenAI call

### Next Step
Begin Task 10 Frontend.

---

## 2026-04-21
### Change Summary
Debugged `/llm/parse-watchlist` and fixed the root cause of generic LLM parser failures by tightening LLM key loading and adding sanitized provider error logging.

### Files Updated
- backend/app/core/config.py
- backend/app/services/llm_parser.py
- docs/llm_query_parser.md
- tasks/lessons.md
- docs/build_log.md

### Verification
- Confirmed runtime was previously loading the LLM key from generic `api_key`
- Reproduced the live provider failure and confirmed OpenAI returned status `401`
- Verified `gpt-4o-mini` is a valid Responses API model with structured output support
- Verified installed OpenAI SDK is present but too old for `client.responses`; parser uses direct HTTP to `/v1/responses`
- Confirmed config now requires `LLM_API_KEY`, `OPENAI_API_KEY`, or a legacy `api_key` that looks like an OpenAI key
- Confirmed current runtime now returns `503` when no valid LLM key is configured instead of sending an unrelated key to OpenAI
- Verified safe logging includes provider status/type/code/message while redacting secret-looking values
- Verified mocked Responses output parses from both `output_text` and nested `output[].content[]`
- Verified unsupported extra fields are rejected
- Ran `python3 -m compileall app` from `backend`

### Next Step
Set `OPENAI_API_KEY` or `LLM_API_KEY` in env for live parser calls, then continue with Task 10 Frontend.

---

## 2026-04-21
### Change Summary
Restarted the local FastAPI server and retried the `/llm/parse-watchlist` curl. The endpoint reaches OpenAI, but the configured `LLM_API_KEY` is rejected by OpenAI with `401 invalid_api_key`.

### Files Updated
- backend/app/services/llm_parser.py
- docs/build_log.md

### Verification
- Restarted the FastAPI server on `127.0.0.1:8000`
- Confirmed runtime config has an LLM key from `LLM_API_KEY` without printing the value
- Confirmed configured model is `gpt-4o-mini`
- Retried `POST /llm/parse-watchlist` with curl
- Observed HTTP `502` response from the app with `{"detail":"LLM parser request failed"}`
- Confirmed server logs show OpenAI returned `401 invalid_api_key`
- Tightened error redaction so provider error logs redact key fragments

### Next Step
Replace the current `LLM_API_KEY` with a valid OpenAI key or set `OPENAI_API_KEY`, restart the server, and rerun the curl.

---

## 2026-04-21
### Change Summary
Fixed `/llm/parse-watchlist` for the actual configured DeepInfra key. The parser now detects `DEEPINFRA_API_KEY`, routes requests to DeepInfra's OpenAI-compatible chat completions endpoint, and still keeps the existing OpenAI Responses API path available for explicit OpenAI configuration.

### Files Updated
- backend/.env.example
- backend/app/core/config.py
- backend/app/services/llm_parser.py
- backend/app/services/llm_prompts.py
- docs/llm_query_parser.md
- tasks/todo.md
- tasks/lessons.md
- docs/build_log.md

### Verification
- Confirmed `src/.env` contains `DEEPINFRA_API_KEY` without printing the secret
- Confirmed runtime config selects `provider=deepinfra`, `key_source=DEEPINFRA_API_KEY`, and model `deepseek-ai/DeepSeek-V3`
- Verified DeepInfra's official OpenAI-compatible endpoint contract
- Ran `python3 -m compileall app` from `backend`
- Verified mocked DeepInfra chat completion output parses and backend defaults are applied
- Restarted FastAPI on `127.0.0.1:8000`
- Verified `GET /health` returns `200`
- Retried `POST /llm/parse-watchlist` with `omega watch under 500` and received `200`
- Confirmed server logs show a successful DeepInfra request without logging secrets

### Next Step
Use the parser output to populate the frontend watchlist form or create a backend endpoint that converts parsed filters into saved watchlist items.

---

## 2026-04-22
### Change Summary
Connected the backend pieces into an end-to-end watchlist processing pipeline. Scheduler runs now load active watchlists, generate and save missing parsed filters, search eBay from those filters, use normalized/enriched listings with backend rules, score candidates, record seen listings and alert history, suppress duplicate alerts, send Telegram notifications only when appropriate, and persist run results in local MVP stores.

### Files Updated
- backend/app/models/watchlist.py
- backend/app/schemas/notification.py
- backend/app/schemas/scheduler.py
- backend/app/schemas/watchlist.py
- backend/app/services/alert_registry.py
- backend/app/services/listing_scoring.py
- backend/app/services/listing_state_store.py
- backend/app/services/telegram_notifications.py
- backend/app/services/watchlist_processor.py
- backend/app/services/watchlist_search_inputs.py
- backend/app/services/watchlist_store.py
- backend/db/migrations/0002_add_watchlist_parsed_filters.sql
- docs/database_schema.md
- docs/prd.md
- docs/scheduler.md
- project-structure.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Ran `python3 -m compileall app` from `backend`
- Ran SQLAlchemy `configure_mappers()` successfully and confirmed `watchlist.parsed_filters` is mapped
- Ran a mocked full pipeline with one active watchlist, fake parser, stubbed eBay result, and fake Telegram notifier
- Verified the first mocked run generated and saved parsed filters, recorded the listing, sent one alert, and persisted alert state
- Verified the second mocked run reused saved filters and skipped the duplicate alert
- Restarted FastAPI on `127.0.0.1:8000`
- Verified `GET /health` returns `200`
- Verified `POST /scheduler/run-once` returns `200` with the new run response shape

### Next Step
Configure live eBay credentials and run one real watchlist cycle, then build the frontend flow for creating watchlists from parsed natural-language input.

---

## 2026-04-22
### Change Summary
Clarified the current eBay credential requirements and improved missing-credential errors for local development. Missing eBay credentials now identify the exact env vars needed without logging or returning secret values.

### Files Updated
- backend/.env.example
- backend/app/api/routes/ebay.py
- backend/app/services/ebay_client.py
- backend/app/services/watchlist_processor.py
- docs/ebay_search.md
- docs/build_log.md

### Verification
- Reviewed current config loading and eBay Browse client token flow
- Confirmed `.env.example` already included the required eBay keys and added comments around required vs optional values
- Ran `python3 -m compileall app` from `backend`
- Verified direct eBay client calls without credentials raise `Missing required eBay env vars for sandbox: EBAY_CLIENT_ID, EBAY_CLIENT_SECRET`
- Verified scheduler-style watchlist processing returns `EbayCredentialsMissingError: Missing required eBay env vars for sandbox: EBAY_CLIENT_ID, EBAY_CLIENT_SECRET`
- Restarted FastAPI on `127.0.0.1:8000`
- Verified `GET /health` returns `200`
- Verified `GET /ebay/search?keyword=omega%20watch` returns `503` with the missing env var names

### Next Step
Set `EBAY_CLIENT_ID` and `EBAY_CLIENT_SECRET`, choose `EBAY_ENVIRONMENT=sandbox` or `production` to match those credentials, then rerun `/scheduler/run-once`.

---

## 2026-04-22
### Change Summary
Added a temporary deterministic eBay mock fallback for local development when live eBay credentials are missing. The real eBay Browse integration remains the primary path when credentials are configured.

### Files Updated
- backend/.env.example
- backend/app/core/config.py
- backend/app/services/ebay_client.py
- docs/ebay_search.md
- tasks/todo.md
- docs/build_log.md

### Verification
- Ran `python3 -m compileall app` from `backend`
- Verified `EBAY_MOCK_FALLBACK` defaults to `true` in development
- Verified the fallback returns deterministic fixed-price and auction listings with seller rating, feedback count, shipping cost, current bid, and bid count
- Verified the import-fee mock listing is excluded by default and included when `allow_import_charges=true`
- Verified disabling mock fallback still raises `Missing required eBay env vars for sandbox: EBAY_CLIENT_ID, EBAY_CLIENT_SECRET`
- Restarted FastAPI on `127.0.0.1:8000`
- Verified `GET /ebay/search?keyword=omega%20watch&max_price=500&desired_condition=used` returns `200` with mock listings

### Next Step
Use the mock fallback to test the scheduler and Telegram flow locally, then replace it with real eBay credentials for live validation.
