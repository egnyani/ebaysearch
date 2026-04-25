# DealRadar AI | AGENTS.md

## Project Overview
DealRadar AI is a personal deal monitoring tool that watches eBay listings for user defined products, filters for trusted sellers, scores listings, and sends Telegram alerts when a meaningful deal appears.

Core stack:
- Frontend: Next.js
- Backend: FastAPI
- Database: Supabase Postgres
- Notifications: Telegram Bot API
- Search source: eBay Browse API
- AI layer: LLM for natural language query parsing and alert explanation

---

## Workflow Orchestration

### 1. Plan First by Default
Use plan mode for any non trivial task.
A non trivial task is anything with more than 3 steps, multiple files, or architectural decisions.

Before implementing:
- restate the task clearly
- identify affected files
- list assumptions
- define validation steps
- write a short implementation plan

If the task changes midway, stop and update the plan before continuing.

### 2. Build in Small Verifiable Steps
Do not make large unverified changes.
After each meaningful step:
- verify logic
- run the relevant test or check
- summarize what changed

Prefer incremental progress over large risky rewrites.

### 3. Verify Before Marking Done
Never mark a task complete unless it has been checked.
Verification may include:
- code runs successfully
- API route returns expected output
- database write works
- scheduled job executes correctly
- Telegram notification sends successfully
- UI renders without breaking existing flows

Always state exactly what was verified.

### 4. Keep Main Context Clean
Use concise internal summaries.
Avoid repeating long context unless necessary.
When a task is completed, update the relevant project docs so future work does not depend on memory.

### 5. Favor Elegant Simplicity
Choose the simplest solution that cleanly solves the problem.
Do not over engineer.
Prefer:
- clear function boundaries
- structured JSON outputs
- readable code
- minimal side effects

### 6. Fix Root Causes
Do not patch symptoms if the root cause is identifiable.
When debugging:
- inspect logs
- inspect failing inputs
- inspect recent changes
- explain the root cause clearly
- fix the cause, not just the visible error

---

## Task Management Rules

### 1. Track Active Work in `tasks/todo.md`
Before starting any major task:
- add the task
- break it into checkable subtasks
- mark status as pending, in progress, blocked, or done

### 2. Capture Learnings in `tasks/lessons.md`
Whenever a bug, correction, or design mistake happens:
- write what went wrong
- write the root cause
- write the prevention rule

### 3. Record Progress in `docs/build_log.md`
After each meaningful implementation step:
- add date
- summarize what was built
- note files changed
- note verification completed
- note next step

### 4. Keep the PRD Aligned
If implementation meaningfully changes product behavior, constraints, or scope, update `docs/prd.md`.

---

## Core Product Rules

### 1. Search Behavior
The system monitors eBay based on saved watchlist rules.
The system does not scrape eBay pages directly unless explicitly approved later.
Use eBay Browse API as the primary search source.

### 2. Seller Trust Rules
For MVP, enforce:
- seller positive feedback >= 98
- seller feedback count must meet configured minimum
- price must satisfy watchlist rule
- listing must match desired condition when condition is specified

### 3. Notification Rules
Do not spam.
Send Telegram alerts only when:
- a new qualifying listing appears
- a better price appears
- a meaningfully stronger listing appears
- a previously unavailable strong listing reappears

### 4. LLM Usage Rules
Use the LLM only for:
- parsing natural language watchlist input into structured filters
- generating concise alert explanations
- soft ranking borderline matches when needed

Do not use the LLM for:
- hard filtering logic
- deduplication
- scheduler logic
- database state decisions

### 5. Reliability Rules
If a dependency fails:
- log the failure
- avoid crashing the whole cycle
- continue processing other watchlist items when safe
- record the failure in logs

---

## Build Priorities

### Phase 1
- project scaffolding
- database schema
- watchlist CRUD
- eBay API integration
- hard filtering
- Telegram alerts

### Phase 2
- LLM query parser
- listing scoring
- duplicate detection
- hourly scheduler
- alert suppression logic

### Phase 3
- frontend improvements
- alert history
- pause and resume search rules
- smarter ranking and explanation

---

## Coding Principles

### Simplicity First
Prefer clear, boring, dependable solutions.

### Minimal Impact
Touch only what needs to change.

### No Silent Magic
If logic is important, make it visible in code or docs.

### Clear Contracts
Functions and APIs should have explicit inputs and outputs.

### Honest State Tracking
Persist enough metadata to explain why an alert was or was not sent.

---

## Required Project Docs
These files must stay updated:
- `docs/prd.md`
- `docs/build_log.md`
- `tasks/todo.md`
- `tasks/lessons.md`

If a task is completed and the docs are not updated, the task is not fully done.