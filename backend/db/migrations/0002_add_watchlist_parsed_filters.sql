-- Store validated LLM parser output for watchlist processing.
-- This keeps natural-language parsing separate from every scheduled run.

alter table watchlist
add column if not exists parsed_filters jsonb;
