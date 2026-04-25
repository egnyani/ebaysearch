# Lessons Learned

## Template
### Date
### Issue
### Root Cause
### Prevention Rule

---

Add entries here whenever:
- a bug is fixed
- a wrong assumption is corrected
- a workflow mistake is discovered
- a design choice should be remembered later

---

## 2026-04-21
### Issue
Required project tracking files were created under nested paths: `tasks/docs/build_log.md` and `tasks/tasks/lessons.md`.

### Root Cause
The intended root-level directories were duplicated under `tasks` during initial setup.

### Prevention Rule
Create required tracking files only at `docs/build_log.md` and `tasks/lessons.md`, matching AGENTS.md exactly.

---

## 2026-04-21
### Issue
The in-memory alert registry failed when a test used `model_copy(update={...})` with a string value for a Decimal field.

### Root Cause
Pydantic `model_copy` does not validate update values by default, so internal service code received a string where a Decimal was expected.

### Prevention Rule
Normalize or validate numeric values at service boundaries before comparing prices or bids, especially in dedupe and scoring logic.

---

## 2026-04-21
### Issue
`/llm/parse-watchlist` returned `{"detail":"LLM parser request failed"}` with no useful local clue.

### Root Cause
The config accepted a generic `api_key` value as the LLM/OpenAI key. That key was not valid for the OpenAI Responses API, causing a live `401` response that was hidden behind a generic `502`.

### Prevention Rule
Use explicit provider-specific env names like `OPENAI_API_KEY` or `LLM_API_KEY` for LLM calls, and log sanitized provider error metadata such as status, error type, and error code.

---

## 2026-04-21
### Issue
The LLM parser sent the configured DeepInfra key to OpenAI and returned a generic parser failure.

### Root Cause
The config and parser assumed every LLM key should use OpenAI Responses API unless it was missing entirely.

### Prevention Rule
Make LLM provider selection explicit or safely auto-detected from provider-specific env vars before sending any live request.
