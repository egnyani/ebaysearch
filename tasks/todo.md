# Task Tracker

## Current Status Legend
- pending
- in progress
- blocked
- done

## Active Tasks

### 0. Repository Docs Alignment
Status: done
- [x] Confirm required docs and tasks paths are present at repo root
- [x] Remove unrelated markdown carryover files
- [x] Keep `project-structure.md` as a useful repo reference
- [x] Verify no accidental nested `docs` or `tasks` folders remain

### 1. Repository Cleanup and Documentation Alignment
Status: done
- [x] Confirm required docs and tasks paths are present at repo root
- [x] Confirm no accidental nested `docs` or `tasks` folders remain
- [x] Align project structure documentation with the scaffold
- [x] Add README
- [x] Confirm local-only files are not moved or deleted

### 2. Backend Foundation
Status: done
- [x] Initialize FastAPI app
- [x] Add environment config
- [x] Add health check route
- [x] Add base logging
- [x] Verify backend scaffold

### 3. Database Setup
Status: done
- [x] Define schema for users
- [x] Define schema for watchlist
- [x] Define schema for listings_seen
- [x] Define schema for alerts_sent
- [x] Add migration-ready schema file
- [x] Add schema reference documentation
- [x] Verify backend still works without a configured database connection

### 4. Database Models
Status: done
- [x] Add backend model definitions for users
- [x] Add backend model definitions for watchlist
- [x] Add backend model definitions for listings_seen
- [x] Add backend model definitions for alerts_sent
- [x] Align models with `backend/db/migrations/0001_initial_schema.sql`
- [x] Verify model imports without requiring a live database

### 5. Watchlist CRUD API
Status: done
- [x] Add watchlist request and response schemas
- [x] Add create watchlist endpoint
- [x] Add list watchlist endpoint
- [x] Add get one watchlist endpoint
- [x] Add update watchlist endpoint
- [x] Add delete watchlist endpoint
- [x] Add pause and resume watchlist endpoints
- [x] Add validation for MVP watchlist constraints
- [x] Verify CRUD API without requiring a live database

### 6. eBay Search Integration
Status: done
- [x] Connect to eBay Browse API
- [x] Implement search client
- [x] Normalize listing response
- [x] Apply seller rating filter
- [x] Apply feedback count filter
- [x] Apply price filter
- [x] Apply condition filter
- [x] Add failure handling
- [x] Verify missing-credential and stubbed search behavior
- [x] Default searches to US marketplace and US item location
- [x] Add getItem detail enrichment for shipping and import charges
- [x] Normalize fixed-price and auction listing fields

### 7. Telegram Notifications
Status: done
- [x] Create bot integration
- [x] Send test message
- [x] Build alert formatter
- [x] Prevent duplicate alerts
- [x] Handle missing credentials and API failures gracefully
- [x] Verify mocked Telegram send without exposing secrets

### 8. Scheduler
Status: done
- [x] Add hourly job runner
- [x] Fetch active watchlist items
- [x] Process each watchlist item
- [x] Persist results
- [x] Add manual trigger for testing
- [x] Keep scheduler separate from eBay and Telegram service logic
- [x] Verify per-watchlist failure isolation

### 9. LLM Query Parser
Status: done
- [x] Design prompt
- [x] Enforce JSON output
- [x] Validate parsed filters
- [x] Handle parser failures
- [x] Apply backend defaults after LLM parsing
- [x] Add manual parser endpoint for testing
- [x] Support DeepInfra-backed parsing from `DEEPINFRA_API_KEY`

### 10. Frontend
Status: pending
- [ ] Build add watchlist form
- [ ] Build active watchlist page
- [ ] Build edit and delete actions
- [ ] Show last checked and last alert

### 11. End-to-End Integration
Status: done
- [x] Load active watchlist items
- [x] Generate and save missing parsed filters
- [x] Run eBay search from parsed filters
- [x] Normalize and enrich listings
- [x] Apply backend filtering rules
- [x] Score listings
- [x] Check seen listings and alert history
- [x] Send Telegram alerts only when appropriate
- [x] Persist processing results
- [x] Verify manual scheduler trigger can run the pipeline

### 12. Temporary eBay Mock Fallback
Status: done
- [x] Add deterministic eBay mock fallback for missing credentials
- [x] Include fixed-price and auction mock listings
- [x] Include seller rating, feedback count, shipping, and import-fee fields
- [x] Keep real eBay integration active when credentials are configured
- [x] Document the fallback env switch
